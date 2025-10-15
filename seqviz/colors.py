def clustal_like_colors():
    """
    返回一个实用的氨基酸配色（简化 ClustalX 风格，便于论文配图）。
    - 疏水: A V I L M F W Y -> 绿色
    - 极性: S T N Q C -> 青色
    - 负电: D E -> 红色
    - 正电: K R H -> 紫色
    - 特殊: G -> 橙色, P -> 黄色
    - 终止: * -> 黑色
    - Gap: - -> 灰色
    未覆盖的字母统一为深灰。
    """
    mapping = {}
    for aa in list("AVILMFWY"):
        mapping[aa] = "#2ca02c"  # green
    for aa in list("STNQC"):
        mapping[aa] = "#17becf"  # cyan
    for aa in list("DE"):
        mapping[aa] = "#d62728"  # red
    for aa in list("KRH"):
        mapping[aa] = "#9467bd"  # purple
    mapping["G"] = "#ff7f0e"  # orange
    mapping["P"] = "#bcbd22"  # yellow-olive
    mapping["*"] = "#000000"
    mapping["-"] = "#9e9e9e"

    # 其他默认
    others = set("ACDEFGHIKLMNPQRSTVWY*-?")
    for aa in others:
        mapping.setdefault(aa, "#4d4d4d")
    return mapping


def _interp_hex(c1: str, c2: str, t: float) -> str:
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    c1 = c1.lstrip('#'); c2 = c2.lstrip('#')
    if len(c1) == 3: c1 = ''.join(ch*2 for ch in c1)
    if len(c2) == 3: c2 = ''.join(ch*2 for ch in c2)
    r1,g1,b1 = int(c1[0:2],16), int(c1[2:4],16), int(c1[4:6],16)
    r2,g2,b2 = int(c2[0:2],16), int(c2[2:4],16), int(c2[4:6],16)
    r = int(r1 + (r2-r1)*t)
    g = int(g1 + (g2-g1)*t)
    b = int(b1 + (b2-b1)*t)
    return f"#{r:02x}{g:02x}{b:02x}"


def hydropathy_unique_colors():
    """
    基于 Kyte–Doolittle 疏水性指数为 20 种氨基酸分配唯一颜色：
    - 最疏水 -> 绿色 (#1a9850)
    - 中性 -> 浅灰 (#f0f0f0)
    - 最亲水 -> 蓝色 (#4575b4)
    保证“一个字母一个颜色”，且与“疏水性”直觉一致（越疏水越绿）。
    """
    kd = {
        'I': 4.5, 'V': 4.2, 'L': 3.8, 'F': 2.8, 'C': 2.5,
        'M': 1.9, 'A': 1.8, 'G': -0.4, 'T': -0.7, 'S': -0.8,
        'W': -0.9, 'Y': -1.3, 'P': -1.6, 'H': -3.2, 'E': -3.5,
        'Q': -3.5, 'D': -3.5, 'N': -3.5, 'K': -3.9, 'R': -4.5,
    }
    vmin, vmax = -4.5, 4.5
    def to_unit(v: float) -> float:
        return (v - vmin) / (vmax - vmin)

    # 三段渐变：蓝 -> 浅灰 -> 绿
    blue = '#4575b4'; gray = '#f0f0f0'; green = '#1a9850'
    def map_color(v: float) -> str:
        t = to_unit(v)
        if t < 0.5:
            # [0,0.5] 蓝->灰
            return _interp_hex(blue, gray, t/0.5)
        else:
            # (0.5,1] 灰->绿
            return _interp_hex(gray, green, (t-0.5)/0.5)

    mapping = {aa: map_color(val) for aa, val in kd.items()}
    mapping['-'] = '#9e9e9e'
    mapping['*'] = '#000000'
    # 兜底
    for aa in set("ACDEFGHIKLMNPQRSTVWY*-?"):
        mapping.setdefault(aa, '#4d4d4d')
    return mapping


def pymol_color_h() -> dict:
    """
    PyMOL color_h 脚本风格（用户提供的 RGB 0-1 列表，转为 HEX）。
    20 个氨基酸均给定固定色值（不同深浅的红/粉），gap/终止额外处理。
    """
    def rgb01_to_hex(r: float, g: float, b: float) -> str:
        R = max(0, min(255, round(r * 255)))
        G = max(0, min(255, round(g * 255)))
        B = max(0, min(255, round(b * 255)))
        return f"#{R:02x}{G:02x}{B:02x}"

    m = {
        'I': rgb01_to_hex(0.996, 0.062, 0.062),  # Ile
        'F': rgb01_to_hex(0.996, 0.109, 0.109),  # Phe
        'V': rgb01_to_hex(0.992, 0.156, 0.156),  # Val
        'L': rgb01_to_hex(0.992, 0.207, 0.207),  # Leu
        'W': rgb01_to_hex(0.992, 0.254, 0.254),  # Trp
        'M': rgb01_to_hex(0.988, 0.301, 0.301),  # Met
        'A': rgb01_to_hex(0.988, 0.348, 0.348),  # Ala
        'G': rgb01_to_hex(0.984, 0.394, 0.394),  # Gly
        'C': rgb01_to_hex(0.984, 0.445, 0.445),  # Cys
        'Y': rgb01_to_hex(0.984, 0.492, 0.492),  # Tyr
        'P': rgb01_to_hex(0.980, 0.539, 0.539),  # Pro
        'T': rgb01_to_hex(0.980, 0.586, 0.586),  # Thr
        'S': rgb01_to_hex(0.980, 0.637, 0.637),  # Ser
        'H': rgb01_to_hex(0.977, 0.684, 0.684),  # His
        'E': rgb01_to_hex(0.977, 0.730, 0.730),  # Glu
        'N': rgb01_to_hex(0.973, 0.777, 0.777),  # Asn
        'Q': rgb01_to_hex(0.973, 0.824, 0.824),  # Gln
        'D': rgb01_to_hex(0.973, 0.875, 0.875),  # Asp
        'K': rgb01_to_hex(0.899, 0.922, 0.922),  # Lys
        'R': rgb01_to_hex(0.899, 0.969, 0.969),  # Arg
        '-': '#9e9e9e',
        '*': '#000000',
    }
    # 未覆盖字母兜底
    for aa in set("ACDEFGHIKLMNPQRSTVWY*-?"):
        m.setdefault(aa, '#4d4d4d')
    return m


def rasmol_shapely() -> dict:
    """
    RasMol Shapely 颜色（按用户提供的分组与描述色）。
    颜色选用常见网页色值近似：
    - Asp(D), Glu(E): bright red -> #ff0000
    - Cys(C), Met(M): yellow -> #ffff00
    - Lys(K), Arg(R): blue -> #0000ff
    - Ser(S), Thr(T): orange -> #ffa500
    - Phe(F), Tyr(Y): medium blue -> #1e90ff
    - Asn(N), Gln(Q): cyan -> #00ffff
    - Gly(G): light gray -> #d3d3d3
    - Leu(L), Val(V), Ile(I): green -> #00cc00
    - Ala(A): dark gray -> #696969
    - Trp(W): pink -> #ff69b4
    - His(H): light blue -> #add8e6
    其他未指定字母为深灰作为兜底。
    """
    m = {}
    # Values from RasMol Shapely table (RGB/HEX)
    for aa in "DE":
        m[aa] = "#E60A0A"  # bright red [230,10,10]
    for aa in "CM":
        m[aa] = "#E6E600"  # yellow [230,230,0]
    for aa in "KR":
        m[aa] = "#145AFF"  # blue [20,90,255]
    for aa in "ST":
        m[aa] = "#FA9600"  # orange [250,150,0]
    for aa in "FY":
        m[aa] = "#3232AA"  # mid blue [50,50,170]
    for aa in "NQ":
        m[aa] = "#00DCDC"  # cyan [0,220,220]
    m["G"] = "#EBEBEB"      # light grey [235,235,235]
    for aa in "LVI":
        m[aa] = "#0F820F"  # green [15,130,15]
    m["A"] = "#C8C8C8"      # dark grey [200,200,200]
    m["W"] = "#B45AB4"      # pink [180,90,180]
    m["H"] = "#8282D2"      # pale blue [130,130,210]
    m["P"] = "#DC9682"      # flesh [220,150,130]
    m["-"] = "#9e9e9e"
    m["*"] = "#000000"
    for aa in set("ACDEFGHIKLMNPQRSTVWY*-?"):
        m.setdefault(aa, "#4d4d4d")
    return m

SCHEMES = {
    "clustal": clustal_like_colors,
    "hydropathy-unique": hydropathy_unique_colors,
    "hydropathy": hydropathy_unique_colors,
    "pymol-color-h": pymol_color_h,
    "pymol": pymol_color_h,
    "rasmol-shapely": rasmol_shapely,
    "shapely": rasmol_shapely,
}

def get_scheme(name: str):
    name = (name or "rasmol-shapely").lower()
    if name not in SCHEMES:
        raise ValueError(f"未知配色方案: {name}")
    return SCHEMES[name]()


def merge_custom_colors(base: dict, custom: dict) -> dict:
    m = dict(base)
    for k, v in (custom or {}).items():
        if not k:
            continue
        m[str(k).upper()] = str(v)
    return m
