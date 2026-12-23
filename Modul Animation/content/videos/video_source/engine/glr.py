"""Headless OpenGL renderer (moderngl + EGL/llvmpipe) for the Bumiliy education videos.

Single forward pass into a 4x MSAA RGBA16F target: RGB = linear colour, A = camera distance (for depth of field).
A 2048^2 shadow map from the key light gives soft PCF shadows. Post-processing (DOF, bloom, tone map, vignette)
runs on the CPU with OpenCV after the read-back.
"""
import numpy as np, cv2, moderngl

VS = """
#version 330
uniform mat4 M; uniform mat4 VP; uniform mat4 LVP; uniform mat3 NM;
in vec3 in_pos; in vec3 in_nrm; in vec3 in_col; in vec2 in_uv;
out vec3 v_wpos; out vec3 v_nrm; out vec3 v_col; out vec4 v_lpos; out vec2 v_uv;
void main(){ vec4 w = M*vec4(in_pos,1.0); v_wpos=w.xyz; v_nrm=NM*in_nrm; v_col=in_col; v_uv=in_uv; v_lpos=LVP*w; gl_Position=VP*w; }
"""
FS = """
#version 330
uniform vec3 cam_pos; uniform vec3 key_dir; uniform vec3 key_col; uniform vec3 fill_dir; uniform vec3 fill_col;
uniform vec3 rim_col; uniform vec3 sky_col; uniform vec3 ground_col;
uniform sampler2DShadow shadow_map; uniform float shadow_on;
uniform vec3 base_mul; uniform vec3 tint; uniform float tint_amt; uniform float rough; uniform float spec;
uniform vec3 emissive; uniform float alpha; uniform float wrap; uniform float sss; uniform float unlit; uniform float rimk;
uniform sampler2D tex; uniform float use_tex; uniform float tex_emissive;
uniform vec3 fog_col; uniform float fog_near; uniform float fog_far; uniform float fog_amt;
in vec3 v_wpos; in vec3 v_nrm; in vec3 v_col; in vec4 v_lpos; in vec2 v_uv;
out vec4 frag;
float shadowf(vec4 lp, float ndl){
  vec3 p = lp.xyz/lp.w*0.5+0.5;
  if(p.x<0.0||p.x>1.0||p.y<0.0||p.y>1.0||p.z>1.0) return 1.0;
  float bias = mix(0.0025, 0.0008, clamp(ndl,0.0,1.0));
  vec2 ts = 1.0/vec2(textureSize(shadow_map,0));
  float s=0.0;
  for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++) s += texture(shadow_map, vec3(p.xy+vec2(x,y)*ts*1.8, p.z-bias));
  return s/9.0;
}
void main(){
  vec3 n = normalize(v_nrm); if(!gl_FrontFacing) n=-n;
  vec3 base = v_col*base_mul;
  vec4 tx = vec4(1.0);
  float ta = 1.0;
  if(use_tex>0.5){ tx = texture(tex, v_uv); tx.rgb = pow(tx.rgb, vec3(2.2)); base = mix(base, tx.rgb, tx.a); ta = tx.a; }
  base = mix(base, tint, tint_amt);
  vec3 V = normalize(cam_pos-v_wpos);
  float dist = length(cam_pos-v_wpos);
  vec3 c;
  if(unlit>0.5){ c = base; }
  else{
    vec3 L = -normalize(key_dir);
    float ndl = dot(n,L);
    float diff = clamp((ndl+wrap)/(1.0+wrap),0.0,1.0);
    float sh = shadow_on>0.5 ? shadowf(v_lpos, ndl) : 1.0;
    vec3 H = normalize(L+V);
    float shin = mix(90.0, 6.0, rough);
    float sp = pow(max(dot(n,H),0.0), shin)*spec*(shin+8.0)/40.0;
    float fd = clamp((dot(n,-normalize(fill_dir))+0.35)/1.35,0.0,1.0);
    float hemi = n.y*0.5+0.5;
    vec3 amb = mix(ground_col, sky_col, hemi);
    float fres = pow(1.0-max(dot(n,V),0.0), 3.0);
    vec3 scatter = base*sss*clamp(1.0-abs(ndl),0.0,1.0)*vec3(1.0,0.55,0.45)*0.35;
    c = base*(amb + key_col*diff*sh + fill_col*fd) + key_col*sp*sh + rim_col*fres*rimk + scatter;
  }
  if(use_tex>0.5 && tex_emissive>0.0) c = mix(c, tx.rgb*tex_emissive, tx.a);
  c += emissive;
  float f = clamp((dist-fog_near)/max(fog_far-fog_near,0.001),0.0,1.0)*fog_amt;
  c = mix(c, fog_col, f);
  frag = vec4(c, alpha < 0.999 ? alpha * ta : dist);
}
"""
SVS = """
#version 330
uniform mat4 M; uniform mat4 LVP; in vec3 in_pos;
void main(){ gl_Position = LVP*M*vec4(in_pos,1.0); }
"""
SFS = """
#version 330
void main(){}
"""
BGVS = """
#version 330
in vec2 in_xy; out vec2 v_xy; void main(){ v_xy=in_xy*0.5+0.5; gl_Position=vec4(in_xy,0.9999,1.0); }
"""
BGFS = """
#version 330
uniform vec3 top; uniform vec3 bottom; uniform vec3 glow; uniform vec2 glow_pos; uniform float glow_r; uniform float far;
in vec2 v_xy; out vec4 frag;
void main(){
  vec3 c = mix(bottom, top, smoothstep(0.0,1.0,v_xy.y));
  float d = distance(v_xy*vec2(0.5625,1.0), glow_pos*vec2(0.5625,1.0));
  c += glow*exp(-d*d/(glow_r*glow_r));
  frag = vec4(c, far);
}
"""


def lin(c):
    """sRGB (0-1 or '#rrggbb') -> linear."""
    if isinstance(c, str):
        h = c.lstrip("#"); c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


QVS = """
#version 330
in vec2 in_xy; out vec2 uv; void main(){ uv=in_xy*0.5+0.5; gl_Position=vec4(in_xy,0.0,1.0); }
"""
DOWN_FS = """
#version 330
uniform sampler2D src; uniform float thresh; uniform float bright; in vec2 uv; out vec4 o;
void main(){ vec2 ts=1.0/vec2(textureSize(src,0));
  vec4 c=(texture(src,uv+ts*vec2(-0.5,-0.5))+texture(src,uv+ts*vec2(0.5,-0.5))+texture(src,uv+ts*vec2(-0.5,0.5))+texture(src,uv+ts*vec2(0.5,0.5)))*0.25;
  if(bright>0.5){ float l=max(c.r,max(c.g,c.b)); c.rgb = c.rgb*max(l-thresh,0.0)/(l+1e-4); }
  o=c; }
"""
BLUR_FS = """
#version 330
uniform sampler2D src; uniform vec2 dir; in vec2 uv; out vec4 o;
void main(){ vec2 ts=dir/vec2(textureSize(src,0));
  float w[5]=float[](0.227027,0.1945946,0.1216216,0.054054,0.016216);
  vec4 c=texture(src,uv)*w[0];
  for(int i=1;i<5;i++){ c+=texture(src,uv+ts*float(i)*1.5)*w[i]; c+=texture(src,uv-ts*float(i)*1.5)*w[i]; }
  o=c; }
"""
FINAL_FS = """
#version 330
uniform sampler2D scene; uniform sampler2D dofb; uniform sampler2D dofb2; uniform sampler2D bloom;
uniform float focus; uniform float aperture; uniform float bloom_amt; uniform float exposure; uniform float sat;
uniform float vig; uniform float grain; uniform float seed; uniform vec2 res; uniform float contrast;
in vec2 uv; out vec4 o;
vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.0,1.0); }
float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))+seed)*43758.5453); }
void main(){
  vec4 sc=texture(scene,uv); vec3 c=sc.rgb;
  if(aperture>0.0){
    float d=sc.a; float coc=clamp(abs(d-focus)/max(d,0.05)*aperture*res.y,0.0,14.0);
    vec3 b1=texture(dofb,uv).rgb; vec3 b2=texture(dofb2,uv).rgb;
    c=mix(c,b1,clamp(coc/4.0,0.0,1.0)); c=mix(c,b2,clamp((coc-4.0)/8.0,0.0,1.0));
  }
  c = c*exposure + texture(bloom,uv).rgb*bloom_amt;
  c = aces(c);
  float g=(c.r+c.g+c.b)/3.0; c=clamp(vec3(g)+(c-vec3(g))*sat,0.0,1.0);
  vec2 q=(uv-0.5)*2.0; float r2=(q.x*q.x+q.y*q.y)*0.55; c*= (1.0-vig)+vig*clamp(1.0-r2,0.0,1.0);
  c = pow(clamp(c,0.0,1.0), vec3(1.0/2.2));
  c = mix(c, c*c*(3.0-2.0*c), contrast);
  c += (hash(floor(uv*res*0.5))-0.5)*grain*2.0;
  o=vec4(clamp(c,0.0,1.0),1.0);
}
"""


def perspective(fovy_deg, aspect, near, far):
    f = 1.0 / np.tan(np.radians(fovy_deg) / 2)
    M = np.zeros((4, 4), np.float32)
    M[0, 0] = f / aspect; M[1, 1] = f; M[2, 2] = (far + near) / (near - far); M[2, 3] = 2 * far * near / (near - far); M[3, 2] = -1
    return M


def ortho(l, r, b, t, n, f):
    M = np.eye(4, dtype=np.float32)
    M[0, 0] = 2 / (r - l); M[1, 1] = 2 / (t - b); M[2, 2] = -2 / (f - n)
    M[0, 3] = -(r + l) / (r - l); M[1, 3] = -(t + b) / (t - b); M[2, 3] = -(f + n) / (f - n)
    return M


def look_at(eye, target, up=(0, 1, 0)):
    eye = np.asarray(eye, np.float32); target = np.asarray(target, np.float32); up = np.asarray(up, np.float32)
    f = target - eye; f /= np.linalg.norm(f) + 1e-9
    s = np.cross(f, up); s /= np.linalg.norm(s) + 1e-9
    u = np.cross(s, f)
    M = np.eye(4, dtype=np.float32)
    M[0, :3] = s; M[1, :3] = u; M[2, :3] = -f
    M[0, 3] = -np.dot(s, eye); M[1, 3] = -np.dot(u, eye); M[2, 3] = np.dot(f, eye)
    return M


class Camera:
    def __init__(self, pos=(0, 1.5, 5), target=(0, 1, 0), fov=40, near=0.05, far=200, focus=None, aperture=0.0, roll=0.0):
        self.pos = np.asarray(pos, np.float32); self.target = np.asarray(target, np.float32)
        self.fov = fov; self.near = near; self.far = far; self.aperture = aperture; self.roll = roll
        self.focus = float(np.linalg.norm(self.pos - self.target)) if focus is None else focus

    def view(self):
        up = np.array([np.sin(self.roll), np.cos(self.roll), 0], np.float32)
        return look_at(self.pos, self.target, up)

    def proj(self, aspect):
        return perspective(self.fov, aspect, self.near, self.far)

    def project(self, p, W, H):
        """World point -> pixel (x, y) and visibility."""
        v = self.proj(W / H) @ self.view() @ np.array([p[0], p[1], p[2], 1], np.float32)
        if v[3] <= 0: return None
        ndc = v[:3] / v[3]
        return ((ndc[0] * 0.5 + 0.5) * W, (1 - (ndc[1] * 0.5 + 0.5)) * H)


DEFAULT_ENV = dict(
    key_dir=(-0.5, -0.75, -0.42), key_col=(1.55, 1.36, 1.15), fill_dir=(0.75, -0.25, 0.35), fill_col=(0.14, 0.16, 0.26),
    rim_col=(0.35, 0.30, 0.40), sky_col=(0.17, 0.17, 0.23), ground_col=(0.09, 0.07, 0.08),
    bg_top=(0.98, 0.90, 0.93), bg_bottom=(0.93, 0.80, 0.86), bg_glow=(0.10, 0.06, 0.08), bg_glow_pos=(0.5, 0.62), bg_glow_r=0.45,
    fog_col=(0.95, 0.86, 0.90), fog_near=8.0, fog_far=40.0, fog_amt=0.0,
    shadow=True, shadow_center=(0, 0.8, 0), shadow_radius=4.0,
    bloom=0.10, bloom_thresh=1.8, exposure=0.92, vignette=0.32, saturation=1.10, grain=0.008, contrast=0.35,
)


class Renderer:
    def __init__(self, W=720, H=1280, msaa=4, shadow_size=2048):
        self.W, self.H = W, H
        self.ctx = moderngl.create_standalone_context(backend="egl")
        ctx = self.ctx
        self.prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.sprog = ctx.program(vertex_shader=SVS, fragment_shader=SFS)
        self.bgprog = ctx.program(vertex_shader=BGVS, fragment_shader=BGFS)
        self.col_ms = ctx.renderbuffer((W, H), 4, samples=msaa, dtype="f2")
        self.dep_ms = ctx.depth_renderbuffer((W, H), samples=msaa)
        self.fbo_ms = ctx.framebuffer([self.col_ms], self.dep_ms)
        self.scene_tex = ctx.texture((W, H), 4, dtype="f2"); self.scene_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.fbo_rs = ctx.framebuffer([self.scene_tex])
        def tex(w, h):
            t = ctx.texture((w, h), 4, dtype="f2"); t.filter = (moderngl.LINEAR, moderngl.LINEAR); t.repeat_x = False; t.repeat_y = False
            return t, ctx.framebuffer([t])
        self.half = [tex(W // 2, H // 2) for _ in range(2)]
        self.quarter = [tex(W // 4, H // 4) for _ in range(3)]
        self.final_tex = ctx.texture((W, H), 4); self.final_fbo = ctx.framebuffer([self.final_tex])
        self.p_down = ctx.program(vertex_shader=QVS, fragment_shader=DOWN_FS)
        self.p_blur = ctx.program(vertex_shader=QVS, fragment_shader=BLUR_FS)
        self.p_final = ctx.program(vertex_shader=QVS, fragment_shader=FINAL_FS)
        self.shadow_tex = ctx.depth_texture((shadow_size, shadow_size))
        self.shadow_tex.compare_func = "<="
        self.shadow_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.shadow_tex.repeat_x = False; self.shadow_tex.repeat_y = False
        self.shadow_fbo = ctx.framebuffer(depth_attachment=self.shadow_tex)
        self.white = ctx.texture((1, 1), 4, bytes([255, 255, 255, 255]))
        quad = np.array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1], np.float32)
        qb = ctx.buffer(quad.tobytes())
        self.bg_vao = ctx.vertex_array(self.bgprog, [(qb, "2f", "in_xy")])
        self.q_down = ctx.vertex_array(self.p_down, [(qb, "2f", "in_xy")])
        self.q_blur = ctx.vertex_array(self.p_blur, [(qb, "2f", "in_xy")])
        self.q_final = ctx.vertex_array(self.p_final, [(qb, "2f", "in_xy")])
        self.frame_no = 0
        self.cache = {}
        self.textures = {}

    # ---------------------------------------------------------------- resources
    def upload(self, mesh, key=None):
        key = key or id(mesh)
        if key in self.cache: return self.cache[key]
        uv = mesh.uv if mesh.uv is not None else np.zeros((len(mesh.pos), 2), np.float32)
        data = np.concatenate([mesh.pos, mesh.nrm, lin(np.clip(mesh.col, 0, 1)), uv], 1).astype(np.float32)
        vbo = self.ctx.buffer(data.tobytes()); ibo = self.ctx.buffer(mesh.idx.astype(np.uint32).tobytes())
        vao = self.ctx.vertex_array(self.prog, [(vbo, "3f 3f 3f 2f", "in_pos", "in_nrm", "in_col", "in_uv")], ibo)
        svao = self.ctx.vertex_array(self.sprog, [(vbo, "3f 32x", "in_pos")], ibo)
        g = dict(vao=vao, svao=svao, vbo=vbo, ibo=ibo, n=len(mesh.idx) * 3)
        self.cache[key] = g; mesh._gpu_key = key
        return g

    def texture(self, rgba, key):
        """rgba: HxWx4 uint8 (row 0 = top). Re-uploads when key is new."""
        if key in self.textures: return self.textures[key]
        h, w = rgba.shape[:2]
        t = self.ctx.texture((w, h), 4, np.ascontiguousarray(rgba[::-1]).tobytes())
        t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 4.0
        self.textures[key] = t
        return t

    def update_texture(self, rgba, key):
        h, w = rgba.shape[:2]
        if key in self.textures and self.textures[key].size == (w, h):
            t = self.textures[key]; t.write(np.ascontiguousarray(rgba[::-1]).tobytes()); t.build_mipmaps(); return t
        if key in self.textures: self.textures[key].release(); del self.textures[key]
        return self.texture(rgba, key)

    def release_textures(self, prefix):
        for k in [k for k in self.textures if str(k).startswith(prefix)]:
            self.textures[k].release(); del self.textures[k]

    # ---------------------------------------------------------------- frame
    def render(self, items, cam, env=None):
        """items: list of dict(mesh=Mesh, M=4x4, mat=dict(...)). Returns float32 HxWx4 (rgb, distance)."""
        E = dict(DEFAULT_ENV); E.update(env or {})
        ctx = self.ctx; W, H = self.W, self.H
        V = cam.view(); P = cam.proj(W / H); VP = P @ V
        # light matrix
        kd = np.asarray(E["key_dir"], np.float32); kd /= np.linalg.norm(kd)
        c = np.asarray(E["shadow_center"], np.float32); r = float(E["shadow_radius"])
        LV = look_at(c - kd * r * 3, c, (0, 1, 0) if abs(kd[1]) < 0.95 else (1, 0, 0))
        LP = ortho(-r, r, -r, r, 0.1, r * 6)
        LVP = LP @ LV
        opaque, trans = [], []
        for it in items:
            m = it.get("mat", {})
            (opaque if (m.get("alpha", 1.0) >= 0.999 and not m.get("additive")) else trans).append(it)
        # shadow pass
        if E["shadow"]:
            self.shadow_fbo.use(); self.shadow_fbo.clear(depth=1.0)
            ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.BLEND); ctx.disable(moderngl.CULL_FACE)
            self.sprog["LVP"].write(LVP.T.tobytes())
            for it in opaque:
                if it.get("mat", {}).get("no_shadow") or it.get("mat", {}).get("unlit"): continue
                g = self.upload(it["mesh"], it.get("key"))
                self.sprog["M"].write(np.asarray(it["M"], np.float32).T.tobytes()); g["svao"].render()
        # main pass
        self.fbo_ms.use(); ctx.viewport = (0, 0, W, H)
        self.fbo_ms.clear(0, 0, 0, cam.far, depth=1.0)
        ctx.disable(moderngl.DEPTH_TEST)
        bp = self.bgprog
        bp["top"].value = tuple(float(x) for x in lin(E["bg_top"])); bp["bottom"].value = tuple(float(x) for x in lin(E["bg_bottom"])); bp["glow"].value = tuple(float(x) for x in E["bg_glow"])
        bp["glow_pos"].value = tuple(E["bg_glow_pos"]); bp["glow_r"].value = float(E["bg_glow_r"]); bp["far"].value = float(cam.far)
        self.bg_vao.render()
        ctx.enable(moderngl.DEPTH_TEST)
        pr = self.prog
        pr["VP"].write(VP.T.tobytes()); pr["LVP"].write(LVP.T.tobytes()); pr["cam_pos"].value = tuple(cam.pos)
        for k in ("key_col", "fill_col", "rim_col", "sky_col", "ground_col"):
            pr[k].value = tuple(float(x) for x in E[k])
        pr["fog_col"].value = tuple(float(x) for x in lin(E["fog_col"]))
        pr["key_dir"].value = tuple(kd); pr["fill_dir"].value = tuple(E["fill_dir"])
        pr["fog_near"].value = float(E["fog_near"]); pr["fog_far"].value = float(E["fog_far"]); pr["fog_amt"].value = float(E["fog_amt"])
        pr["shadow_on"].value = 1.0 if E["shadow"] else 0.0
        self.shadow_tex.use(location=1); pr["shadow_map"].value = 1
        pr["tex"].value = 0
        ctx.disable(moderngl.BLEND)
        for it in opaque: self._draw(it)
        if trans:
            def dist(it):
                M = np.asarray(it["M"]); return -np.linalg.norm(M[:3, 3] - cam.pos)
            trans.sort(key=dist)
            ctx.enable(moderngl.BLEND); ctx.depth_mask = False
            for it in trans:
                if it.get("mat", {}).get("additive"):
                    ctx.blend_func = (moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE)
                else:
                    ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE)
                self._draw(it)
            ctx.depth_mask = True; ctx.disable(moderngl.BLEND)
        ctx.copy_framebuffer(self.fbo_rs, self.fbo_ms)
        self._last = (cam, E)
        return None

    def _pass(self, vao, fbo, size):
        fbo.use(); self.ctx.viewport = (0, 0, size[0], size[1]); vao.render()

    def finish(self):
        """GPU post: DOF + bloom + ACES + vignette + gamma + grain. Returns uint8 HxWx3."""
        cam, E = self._last; ctx = self.ctx; W, H = self.W, self.H
        ctx.disable(moderngl.DEPTH_TEST); ctx.disable(moderngl.BLEND)
        hw, hh = W // 2, H // 2; qw, qh = W // 4, H // 4
        (h0, f0), (h1, f1) = self.half
        (q0, g0), (q1, g1), (q2, g2) = self.quarter
        pd, pb = self.p_down, self.p_blur
        # half-res copy -> blur (DOF level 1)
        self.scene_tex.use(0); pd["src"].value = 0; pd["bright"].value = 0.0; pd["thresh"].value = 0.0
        self._pass(self.q_down, f0, (hw, hh))
        h0.use(0); pb["src"].value = 0; pb["dir"].value = (1.0, 0.0); self._pass(self.q_blur, f1, (hw, hh))
        h1.use(0); pb["dir"].value = (0.0, 1.0); self._pass(self.q_blur, f0, (hw, hh))     # h0 = dof blur 1
        # quarter-res: wide blur (DOF level 2) and bloom
        h0.use(0); pd["bright"].value = 0.0; self._pass(self.q_down, g1, (qw, qh))
        q1.use(0); pb["dir"].value = (1.0, 0.0); self._pass(self.q_blur, g2, (qw, qh))
        q2.use(0); pb["dir"].value = (0.0, 1.0); self._pass(self.q_blur, g1, (qw, qh))     # q1 = dof blur 2
        self.scene_tex.use(0); pd["bright"].value = 1.0; pd["thresh"].value = float(E["bloom_thresh"])
        self._pass(self.q_down, f1, (hw, hh))
        h1.use(0); pd["bright"].value = 0.0; self._pass(self.q_down, g0, (qw, qh))
        for _ in range(2):
            q0.use(0); pb["dir"].value = (2.0, 0.0); self._pass(self.q_blur, g2, (qw, qh))
            q2.use(0); pb["dir"].value = (0.0, 2.0); self._pass(self.q_blur, g0, (qw, qh))  # q0 = bloom
        pf = self.p_final
        self.scene_tex.use(0); h0.use(1); q1.use(2); q0.use(3)
        pf["scene"].value = 0; pf["dofb"].value = 1; pf["dofb2"].value = 2; pf["bloom"].value = 3
        pf["focus"].value = float(cam.focus); pf["aperture"].value = float(cam.aperture)
        pf["bloom_amt"].value = float(E["bloom"]); pf["exposure"].value = float(E["exposure"]); pf["sat"].value = float(E["saturation"])
        pf["vig"].value = float(E["vignette"]); pf["grain"].value = float(E["grain"]); pf["seed"].value = float(self.frame_no % 977)
        pf["res"].value = (float(W), float(H)); pf["contrast"].value = float(E.get("contrast", 0.35))
        self._pass(self.q_final, self.final_fbo, (W, H))
        self.frame_no += 1
        raw = self.final_fbo.read(components=3)
        return np.frombuffer(raw, np.uint8).reshape(H, W, 3)[::-1]

    def _draw(self, it):
        pr = self.prog; m = it.get("mat", {})
        g = self.upload(it["mesh"], it.get("key"))
        M = np.asarray(it["M"], np.float32)
        try:
            NM = np.linalg.inv(M[:3, :3]).T
        except np.linalg.LinAlgError:
            return  # degenerate (zero-scale) item: nothing to draw
        pr["M"].write(M.T.tobytes()); pr["NM"].write(np.ascontiguousarray(NM.T).astype(np.float32).tobytes())
        pr["base_mul"].value = tuple(float(x) for x in lin(m.get("color", (1, 1, 1))))
        pr["tint"].value = tuple(float(x) for x in lin(m.get("tint", (1, 1, 1)))); pr["tint_amt"].value = float(m.get("tint_amt", 0.0))
        pr["rough"].value = float(m.get("rough", 0.6)); pr["spec"].value = float(m.get("spec", 0.25))
        pr["emissive"].value = tuple(float(x) for x in m.get("emissive", (0, 0, 0))); pr["alpha"].value = float(m.get("alpha", 1.0))
        pr["wrap"].value = float(m.get("wrap", 0.35)); pr["sss"].value = float(m.get("sss", 0.0))
        pr["unlit"].value = 1.0 if m.get("unlit") else 0.0; pr["rimk"].value = float(m.get("rim", 0.0))
        if m.get("tex") is not None:
            m["tex"].use(location=0); pr["use_tex"].value = 1.0; pr["tex_emissive"].value = float(m.get("tex_emissive", 0.0))
        else:
            self.white.use(location=0); pr["use_tex"].value = 0.0; pr["tex_emissive"].value = 0.0
        g["vao"].render()


# ---------------------------------------------------------------- post (CPU)
def aces(x):
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)


_VIG = {}


def post(img, cam, env=None, seed=0):
    E = dict(DEFAULT_ENV); E.update(env or {})
    H, W = img.shape[:2]
    rgb = img[..., :3] * float(E["exposure"]); dist = img[..., 3]
    # depth of field (thin-lens circle of confusion, 3 blur levels)
    if cam.aperture > 0:
        coc = np.abs(dist - cam.focus) / np.maximum(dist, 0.05) * cam.aperture * H
        coc = np.clip(coc, 0, 14)
        small = cv2.resize(rgb, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        b1 = cv2.resize(cv2.GaussianBlur(small, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_LINEAR)
        b2 = cv2.resize(cv2.GaussianBlur(small, (0, 0), 4.0), (W, H), interpolation=cv2.INTER_LINEAR)
        w1 = np.clip(coc / 4.0, 0, 1)[..., None]; w2 = np.clip((coc - 4.0) / 8.0, 0, 1)[..., None]
        rgb = rgb * (1 - w1) + b1 * w1
        rgb = rgb * (1 - w2) + b2 * w2
    # bloom
    if E["bloom"] > 0:
        lum = rgb.max(-1, keepdims=True)
        bright = rgb * np.clip(lum - E["bloom_thresh"], 0, None) / (lum + 1e-4)
        q = cv2.resize(bright, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bl = cv2.GaussianBlur(q, (0, 0), 6) + cv2.GaussianBlur(q, (0, 0), 16)
        rgb = rgb + cv2.resize(bl, (W, H), interpolation=cv2.INTER_LINEAR) * E["bloom"]
    out = aces(rgb)
    # saturation
    g = out.mean(-1, keepdims=True); out = np.clip(g + (out - g) * E["saturation"], 0, 1)
    # vignette
    key = (W, H)
    if key not in _VIG:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r2 = ((xx - W / 2) / (W / 2)) ** 2 * 0.55 + ((yy - H / 2) / (H / 2)) ** 2 * 0.55
        _VIG[key] = np.clip(1 - r2, 0, 1)[..., None]
    out = out * (1 - E["vignette"] + E["vignette"] * _VIG[key])
    out = np.power(np.clip(out, 0, 1), 1 / 2.2)
    if E["grain"] > 0:
        rng = np.random.default_rng(seed)
        out = out + rng.normal(0, E["grain"], (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
