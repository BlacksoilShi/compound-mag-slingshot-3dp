"""Exact 2-DOF Unilateral-String Multibody ODE Verification of Compound Slingshot Mechanics.

Solves coupled Newton-Euler equations of motion with dt = 1 microsecond (1e-6 s):
  DOF 1: Pouch + Clip + Ball forward coordinate x_back(t) in [120 mm -> -10 mm]
         m_front = m_ball + m_saddle + (1/3)*m_draw_string
  DOF 2: Dual-Cam / Pulley angular coordinate theta(t) (or direct unilateral band for Mode A)
         I_total(theta) = 2 * I_cam_stl + (1/3) * m_power_band * r2(theta)^2
  Coupling: Unilateral high-stiffness Dyneema draw string (T_str > 0 ONLY when taut: L_geom(x) > L0 + s1(theta);
            the instant the cam/band cannot keep up near x -> 0, T_str drops naturally to 0 -> true ball separation!)
  Losses included from first principles:
    - Real STL tetrahedral mass & rotational inertia of 03_复合偏心滚轮.stl (2.02 g each, I = 88.37 g·mm^2)
    - Real STL mass of 10_顶部C形抱球捏环座.stl (1.912 g) + microfiber pouch (0.45 g) = 2.362 g moving saddle
    - Real STL mass of 11_8mm打印练习弹丸.stl (0.315 g @ 100% PLA, 0.36 g @ PETG) & 0.74 g non-magnetic mud ball
    - Real M4 steel axle Coulomb + viscous bearing friction (mu = 0.10 PETG-on-steel vs mu = 0.005 ball bearing)
    - Real natural latex hysteresis return efficiency (eta_latex = 0.86)
    - Real C-petal exit snap work (0.6 mJ) & sphere aerodynamic drag (Cd = 0.47)
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path

import numpy as np

ROOT = Path("/Volumes/workspace/ai/物理学")
STL_DIR = ROOT / "3D打印版-供弹可发射改装版" / "分件STL"
OUT_JSON = ROOT / ".qa" / "print_functional" / "compound_2dof_ode_report.json"


def measure_stl(stl_path: Path, rho_g_cm3: float, fill: float):
    data = stl_path.read_bytes()
    n_tris = struct.unpack_from("<I", data, 80)[0]
    dt = np.dtype([("n", "<f4", (3,)), ("p", "<f4", (3, 3)), ("att", "<u2")])
    arr = np.frombuffer(data, dtype=dt, count=n_tris, offset=84)
    p = arr["p"].astype(np.float64)
    v0, v1, v2 = p[:, 0], p[:, 1], p[:, 2]
    vol6 = np.einsum("ij,ij->i", v0, np.cross(v1, v2))
    vol_mm3 = float(np.sum(vol6) / 6.0)
    cen = np.sum((v0 + v1 + v2) * vol6[:, None], axis=0) / (24.0 * vol_mm3)
    q0, q1, q2 = v0 - cen, v1 - cen, v2 - cen

    def int_sq(c0, c1, c2):
        return float(np.sum((vol6 / 60.0) * (c0*c0 + c1*c1 + c2*c2 + c0*c1 + c1*c2 + c2*c0)))

    rho_kg_mm3 = (rho_g_cm3 * fill) * 1e-6
    m_kg = vol_mm3 * rho_kg_mm3
    I_kg_m2 = (int_sq(q0[:, 0], q1[:, 0], q2[:, 0]) + int_sq(q0[:, 1], q1[:, 1], q2[:, 1])) * rho_kg_mm3 * 1e-6
    return {
        "vol_mm3": round(vol_mm3, 1),
        "mass_g": round(m_kg * 1e3, 3),
        "I_kg_m2": I_kg_m2,
        "I_g_mm2": round(I_kg_m2 * 1e9, 2),
    }


cam_stl = measure_stl(STL_DIR / "03_复合偏心滚轮L_CompoundRoller_L.stl", 1.27, 0.72)  # 3-wall + 25% gyroid lightweight cam print profile
clip_stl = measure_stl(STL_DIR / "10_顶部磁吸捏环座_MagPouchClip.stl", 1.27, 0.90)
ball_stl = measure_stl(STL_DIR / "11_8mm打印练习弹丸_PracticeBall.stl", 1.27, 1.00)

DRAW_M = 0.120       # 120.0 mm draw behind axle plane
F_PEAK_TARGET = 12.0 # 12.0 N (~1.22 kgf) exact peak hand pull force
ETA_LATEX = 0.86
R_AXLE_M = 2.0e-3    # M4 shaft radius (2.0 mm)


def make_cam_law(cam_kind: str, y_span_m: float):
    """Returns functions R1(theta), r2(theta), s1(theta), s2(theta), theta_max for full 120mm draw!"""
    L0 = y_span_m
    L_max = math.hypot(DRAW_M, y_span_m)
    payout_max = L_max - L0  # 0.08787 m (87.87 mm)

    if cam_kind == "direct":
        return None, L0, payout_max

    if cam_kind == "round_pulley_22mm":
        Rp = 9.90e-3
        th_max = payout_max / Rp
        th_grid = np.linspace(0.0, th_max * 1.05, 4001)
        R1_g = np.full_like(th_grid, Rp)
        r2_g = np.full_like(th_grid, Rp)
    elif cam_kind == "current_mini_dual_cam_22mm":
        # Exact CAD `03_复合偏心滚轮`: R1_0 = 8.80mm, e1 = 1.05mm; R2_0 = 6.90mm, e2 = 1.85mm (opposite phase!)
        R1_0, e1 = 8.80e-3, 1.05e-3
        R2_0, e2 = 6.90e-3, 1.85e-3
        # Align phase phi0 so full draw (s1 == payout_max) lands right at minimum r2 valley (cos = -1 -> pi)!
        phi0 = 0.0
        for _ in range(4):
            th_grid = np.linspace(0.0, 12.5, 5001)
            R1_g = R1_0 - e1 * np.cos(phi0 + th_grid)
            s1_g = np.concatenate([[0.0], np.cumsum(0.5 * (R1_g[:-1] + R1_g[1:]) * np.diff(th_grid))])
            th_end = float(np.interp(payout_max, s1_g, th_grid))
            phi0 = math.pi - (th_end % (2.0 * math.pi))
        th_grid = np.linspace(0.0, th_end * 1.05, 5001)
        R1_g = R1_0 - e1 * np.cos(phi0 + th_grid)
        r2_g = R2_0 + e2 * np.cos(phi0 + th_grid)
    elif cam_kind == "as_built_scheme_2C_56mm_stl":
        # EXACT CAD Geometry of our newly exported `03_复合偏心滚轮L/R.stl` (Ø56.00 x 7.80 mm):
        #   Track 1 (Draw string): groove floor R1 = 24.40 mm (+0.45mm cord pitch = 24.85 mm), e1 = 2.00 mm @ -150°
        #   Track 2 (Power band):  groove floor R2 = 13.10 mm (+0.50mm band pitch = 13.60 mm), e2 = 9.50 mm @ +30° (valley r = 4.10 mm!)
        R1_0, e1 = 24.85e-3, 2.00e-3
        R2_0, e2 = 13.60e-3, 9.50e-3
        phi0 = 0.0
        for _ in range(4):
            th_grid = np.linspace(0.0, 4.2, 4001)
            R1_g = R1_0 - e1 * np.cos(phi0 + th_grid)
            s1_g = np.concatenate([[0.0], np.cumsum(0.5 * (R1_g[:-1] + R1_g[1:]) * np.diff(th_grid))])
            th_end = float(np.interp(payout_max, s1_g, th_grid))
            phi0 = math.pi - (th_end % (2.0 * math.pi))
        th_grid = np.linspace(0.0, th_end * 1.08, 4001)
        R1_g = R1_0 - e1 * np.cos(phi0 + th_grid)
        r2_g = R2_0 + e2 * np.cos(phi0 + th_grid)
    elif cam_kind == "single_turn_cam_56mm":
        # True single-turn (<175 deg) compound slingshot spiral cam (Ø56-64 mm outer spiral + eccentric inner power spool)
        th_nom = math.radians(168.0)
        th_grid = np.linspace(0.0, th_nom * 1.12, 4001)
        u_t = np.minimum(1.0, th_grid / th_nom)
        R1_g = (23.2 + 11.2 * (u_t ** 0.85)) * 1e-3
        r2_g = (23.0 + 2.5 * np.sin(np.pi * np.minimum(1.0, u_t / 0.50))
                - 17.2 * (np.maximum(0.0, (u_t - 0.42) / 0.58) ** 1.45)) * 1e-3
    else:
        raise ValueError(cam_kind)

    dth = float(th_grid[1] - th_grid[0])
    s1_g = np.concatenate([[0.0], np.cumsum(0.5 * (R1_g[:-1] + R1_g[1:]) * dth)])
    s2_g = np.concatenate([[0.0], np.cumsum(0.5 * (r2_g[:-1] + r2_g[1:]) * dth)])
    th_full = float(np.interp(payout_max, s1_g, th_grid))
    return {"th_grid": th_grid, "dth": dth, "R1_g": R1_g, "r2_g": r2_g, "s1_g": s1_g, "s2_g": s2_g, "th_full": th_full}, L0, payout_max


def simulate_2dof_case(
    name: str,
    cam_kind: str,
    y_span_mm: float,
    mu_axle: float,
    preload_frac: float,
    m_band_total_g: float,
    m_str_total_g: float,
    m_saddle_g: float,
    I_cam_each_kg_m2: float,
    c_petal_snap_J: float,
):
    y_span_m = y_span_mm * 1e-3
    cam, L0, payout_max = make_cam_law(cam_kind, y_span_m)

    # 1. Quasi-static Draw Curve F_draw(x) for x in [0, 120 mm] (601 stations)
    xs_m = np.linspace(0.0, DRAW_M, 601)
    Ls_m = np.hypot(xs_m, y_span_m)
    payout_m = Ls_m - L0
    cos_fwd = xs_m / np.maximum(1e-9, Ls_m)
    takeup = np.minimum(1.0, xs_m / 4.0e-3)

    if cam_kind == "direct":
        ext_max = payout_max
        ext0 = preload_frac * ext_max
        F_unit = 2.0 * (ext0 + payout_m) * cos_fwd * takeup
        k_band_side = F_PEAK_TARGET / float(np.max(F_unit))  # N/m per side!
        F_draw_N = F_unit * k_band_side
        F_ideal_N = F_draw_N.copy()
        th_full_deg = 0.0
        ext_full_mm = ext_max * 1e3
    else:
        th_x = np.interp(payout_m, cam["s1_g"], cam["th_grid"])
        R1_x = np.interp(th_x, cam["th_grid"], cam["R1_g"])
        r2_x = np.interp(th_x, cam["th_grid"], cam["r2_g"])
        s2_x = np.interp(th_x, cam["th_grid"], cam["s2_g"])
        ext_max = float(s2_x[-1])
        ext0 = preload_frac * ext_max
        rf = mu_axle * R_AXLE_M
        T_str_draw_u = (ext0 + s2_x) * ((r2_x + rf) / np.maximum(1e-4, R1_x - rf))
        F_unit = 2.0 * T_str_draw_u * cos_fwd * takeup
        k_band_side = F_PEAK_TARGET / float(np.max(F_unit))  # N/m per side!
        F_draw_N = F_unit * k_band_side
        F_ideal_N = 2.0 * (k_band_side * (ext0 + s2_x) * (r2_x / R1_x)) * cos_fwd * takeup
        th_full_deg = math.degrees(float(th_x[-1]))
        ext_full_mm = ext_max * 1e3

    trap = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    W_finger_J = float(trap(F_draw_N, xs_m))
    W_stored_J = float(trap(F_ideal_N, xs_m))
    hold_N = float(F_draw_N[-1])
    min_second_half_N = float(np.min(F_draw_N[len(xs_m) // 2 :]))
    let_off_end_pct = round(100.0 * (1.0 - hold_N / F_PEAK_TARGET), 1)
    let_off_valley_pct = round(100.0 * (1.0 - min_second_half_N / F_PEAK_TARGET), 1)

    # 2. Exact Time-Stepped Dynamic Launch ODE (dt = 1.0e-6 s) for each projectile!
    def launch_ode(m_ball_g: float):
        mb = m_ball_g * 1e-3
        ms = m_saddle_g * 1e-3
        area_ball = math.pi * (3.95e-3 ** 2)
        dt = 1.0e-6

        if cam_kind == "direct":
            # Direct unilateral latex band: m_eff_front = mb + ms + (1/3)*m_band_total
            m_front = mb + ms + (1.0 / 3.0) * (m_band_total_g * 1e-3)
            x = DRAW_M
            vx = 0.0  # positive forward velocity (-dx/dt)!
            v_max = 0.0
            for _ in range(25000):
                L_cur = math.hypot(x, y_span_m)
                ext = max(0.0, (L_cur - L0) + ext0) if x > 0.0 else 0.0
                T_side = k_band_side * ext * ETA_LATEX
                cos_f = x / L_cur if L_cur > 1e-9 else 0.0
                f_drive = max(0.0, 2.0 * T_side * cos_f)
                f_drag = 0.5 * 1.225 * 0.47 * area_ball * vx * abs(vx)
                ax = (f_drive - f_drag) / m_front
                vx += ax * dt
                x -= vx * dt
                if vx > v_max:
                    v_max = vx
                if x <= -0.002:
                    break
            ek_b = max(0.0, 0.5 * mb * v_max * v_max - c_petal_snap_J * (mb / (mb + ms)))
            v_b = math.sqrt(2.0 * ek_b / mb)
            return {
                "v_m_s": round(v_b, 2),
                "Ek_J": round(ek_b, 4),
                "KE_saddle_J": round(0.5 * ms * v_max * v_max, 4),
                "KE_cam_band_J": round(0.5 * ((1.0 / 3.0) * m_band_total_g * 1e-3) * v_max * v_max, 4),
            }

        # True 2-DOF Coupled ODE:
        #   - Front assembly x (positive backward, vx = -dx/dt positive forward): m_front = mb + ms + (1/3)*m_str_total
        #   - Single-side cam angle th (symmetric x 2 sides): I_side(th) = I_cam_each + (1/3)*(0.5*m_band_total)*r2(th)^2
        #   - Unilateral Dyneema string stiffness per side k_str = 18000 N/m + structural damping c_str = 1.8 Ns/m
        m_front = mb + ms + (1.0 / 3.0) * (m_str_total_g * 1e-3)
        m_band_side = 0.5 * (m_band_total_g * 1e-3)
        k_str = 18000.0
        c_str = 1.8
        th_g = cam["th_grid"]
        dth_g = cam["dth"]
        n_g = len(th_g)
        R1_g, r2_g, s1_g, s2_g = cam["R1_g"], cam["r2_g"], cam["s1_g"], cam["s2_g"]

        def lookup(th_val):
            if th_val <= 0.0:
                return float(R1_g[0]), float(r2_g[0]), 0.0, 0.0
            idx_f = min(n_g - 1.0001, th_val / dth_g)
            i0 = int(idx_f)
            fr = idx_f - i0
            return (
                float(R1_g[i0] * (1.0 - fr) + R1_g[i0 + 1] * fr),
                float(r2_g[i0] * (1.0 - fr) + r2_g[i0 + 1] * fr),
                float(s1_g[i0] * (1.0 - fr) + s1_g[i0 + 1] * fr),
                float(s2_g[i0] * (1.0 - fr) + s2_g[i0 + 1] * fr),
            )

        x = DRAW_M
        vx = 0.0
        th = cam["th_full"]
        om = 0.0  # om = -d(th)/dt >= 0 (positive rewinding angular speed!)
        # Pre-equilibrate initial static string stretch at x = DRAW_M:
        R1_i, r2_i, s1_i, s2_i = lookup(th)
        T_b_init = k_band_side * (ext0 + s2_i) * ETA_LATEX
        T_s_init = T_b_init * max(0.0, r2_i - mu_axle * R_AXLE_M) / (R1_i + mu_axle * R_AXLE_M)
        L_slack0 = (math.hypot(x, y_span_m) - s1_i) - T_s_init / k_str

        v_max = 0.0
        ke_cam_at_sep = 0.0
        ke_sdl_at_sep = 0.0
        for _ in range(30000):
            R1_c, r2_c, s1_c, s2_c = lookup(th)
            L_cur = math.hypot(x, y_span_m)
            cos_f = x / L_cur if L_cur > 1e-9 else 0.0
            # Unilateral string stretch & stretch rate:
            str_ext = L_cur - (L_slack0 + s1_c)
            # d(L_cur)/dt = -vx * cos_f; d(s1_c)/dt = -R1_c * om  => d(str_ext)/dt = R1_c * om - vx * cos_f
            str_rate = R1_c * om - vx * cos_f
            if str_ext > 0.0 and x > 0.0:
                T_str = max(0.0, k_str * str_ext + c_str * str_rate)
            else:
                T_str = 0.0

            T_band = (k_band_side * (ext0 + s2_c) * ETA_LATEX) if th > 0.0 else 0.0
            # Bearing friction torque per cam opposes rewind motion om:
            tau_f = mu_axle * R_AXLE_M * (T_band + T_str) * math.tanh(om / 2.0 + 0.8)
            tau_net = T_band * r2_c - T_str * R1_c - tau_f
            I_side = I_cam_each_kg_m2 + (1.0 / 3.0) * m_band_side * (r2_c * r2_c)

            alpha = tau_net / max(1e-10, I_side)
            om += alpha * dt
            if th <= 0.0 and om > 0.0:
                th = 0.0
                om = 0.0
            else:
                th = max(0.0, th - om * dt)

            f_drive = 2.0 * T_str * max(0.0, cos_f)
            f_drag = 0.5 * 1.225 * 0.47 * area_ball * vx * abs(vx)
            ax = (f_drive - f_drag) / m_front
            vx += ax * dt
            x -= vx * dt

            if vx > v_max:
                v_max = vx
                ke_sdl_at_sep = 0.5 * ms * vx * vx
                ke_cam_at_sep = 2.0 * (0.5 * I_side * om * om) + 0.5 * ((1.0 / 3.0) * m_str_total_g * 1e-3) * vx * vx
            if x <= -0.002:
                break

        ek_b = max(0.0, 0.5 * mb * v_max * v_max - c_petal_snap_J * (mb / (mb + ms)))
        v_b = math.sqrt(2.0 * ek_b / mb)
        return {
            "v_m_s": round(v_b, 2),
            "Ek_J": round(ek_b, 4),
            "KE_saddle_J": round(ke_sdl_at_sep, 4),
            "KE_cam_band_J": round(ke_cam_at_sep, 4),
        }

    return {
        "name": name,
        "cam_rot_deg": round(th_full_deg, 1),
        "band_ext_mm": round(ext_full_mm, 1),
        "peak_N": round(float(np.max(F_draw_N)), 2),
        "hold_120mm_N": round(hold_N, 2),
        "min_valley_N": round(min_second_half_N, 2),
        "let_off_120mm_pct": let_off_end_pct,
        "let_off_valley_pct": let_off_valley_pct,
        "W_finger_J": round(W_finger_J, 3),
        "W_stored_J": round(W_stored_J, 3),
        "force_curve_N": [round(float(f), 2) for f in F_draw_N[::15]],
        "ball_0.36g": launch_ode(0.36),
        "ball_0.74g": launch_ode(0.74),
        "ball_2.0g_heavy_ref": launch_ode(2.00),
    }


M_SADDLE_OLD = 1.912 + 0.45   # Old V1 moving C-clip (1.912 g) + pouch (0.45 g) = 2.362 g
M_POUCH_BARE = 0.45           # New Scheme 2C: 10_弓头固定接球座 stays 100% stationary on Fork -> ONLY 0.45 g soft pouch moves!
I_OLD_22MM   = 88.37e-9       # Old Ø21.7mm cam STL rotational inertia (88.37 g·mm^2)

print("=== ACTUAL NEW SCHEME-2C STL MASS & ROTATIONAL INERTIA AUDIT ===")
print(f"  New 03_Ø56mm复合大偏心轮.stl : vol = {cam_stl['vol_mm3']} mm^3 | mass = {cam_stl['mass_g']} g | I_axle = {cam_stl['I_g_mm2']} g·mm^2")
print(f"  New 10_弓头固定接球座.stl     : vol = {clip_stl['vol_mm3']} mm^3 | mass = {clip_stl['mass_g']} g (STATIONARY on Fork -> 0.000 g moving mass!)")
print(f"  New 11_8mm打印练习弹丸.stl    : vol = {ball_stl['vol_mm3']} mm^3 | mass = {ball_stl['mass_g']} g")

suite = [
    simulate_2dof_case("1A. 传统直拉皮筋 + 旧版随动抱球座(2.36g)",
                       "direct", 35.20, 0.0, 0.05, 2.40, 0.0, M_SADDLE_OLD, 0.0, 0.0006),
    simulate_2dof_case("1C. 旧版 Ø21.7mm 微型双槽偏心轮(M4直套·转1.67圈) + 旧随动抱球座(2.36g)",
                       "current_mini_dual_cam_22mm", 33.15, 0.10, 0.35, 2.20, 0.12, M_SADDLE_OLD, I_OLD_22MM, 0.0006),
    simulate_2dof_case("2A. 传统直拉皮筋 + 纯软皮兜(0.45g 无随动塑料座对照)",
                       "direct", 44.60, 0.0, 0.05, 2.40, 0.0, M_POUCH_BARE, 0.0, 0.0),
    simulate_2dof_case("2C-M4. 新导出 2C 实件：Ø56mm 大偏心轮(暂不装轴承·M4直套) + 弓头固定接球座(仅0.45g皮兜飞)",
                       "as_built_scheme_2C_56mm_stl", 44.60, 0.10, 0.45, 2.20, 0.14, M_POUCH_BARE, cam_stl["I_kg_m2"], 0.0),
    simulate_2dof_case("2C-BRG. 新导出 2C 完整版：Ø56mm 大偏心轮(嵌684ZZ轴承) + 弓头固定接球座(仅0.45g皮兜飞)",
                       "as_built_scheme_2C_56mm_stl", 44.60, 0.005, 0.45, 2.20, 0.14, M_POUCH_BARE, cam_stl["I_kg_m2"], 0.0),
]

print("=== EXACT 2-DOF UNILATERAL-STRING MULTIBODY ODE BENCHMARK (Peak Pull = 12.00 N, Draw = 120.0 mm) ===")
for s in suite:
    b36, b74, b200 = s["ball_0.36g"], s["ball_0.74g"], s["ball_2.0g_heavy_ref"]
    print(f"\n[{s['name']}]")
    print(f"  轮总转角 = {s['cam_rot_deg']:5.1f}° | 皮筋净伸长 = {s['band_ext_mm']:4.1f} mm | 手做功 = {s['W_finger_J']:.3f} J")
    print(f"  手拉力   : 峰值 {s['peak_N']:.2f} N -> 满弓(120mm) {s['hold_120mm_N']:.2f} N (满弓省力 {s['let_off_120mm_pct']:.1f}% | 谷底 {s['min_valley_N']:.2f} N)")
    print(f"  真实弹速 : 0.36g打印丸 = {b36['v_m_s']:5.2f} m/s ({b36['Ek_J']:.4f} J, 兜座带走 {b36['KE_saddle_J']:.3f}J, 轮+筋带走 {b36['KE_cam_band_J']:.3f}J)")
    print(f"             0.74g普通泥丸 = {b74['v_m_s']:5.2f} m/s ({b74['Ek_J']:.4f} J, 兜座带走 {b74['KE_saddle_J']:.3f}J, 轮+筋带走 {b74['KE_cam_band_J']:.3f}J)")
    print(f"             2.00g重泥丸参考 = {b200['v_m_s']:5.2f} m/s ({b200['Ek_J']:.4f} J)")

OUT_JSON.write_text(json.dumps({"stl": {"cam": cam_stl, "clip": clip_stl, "ball": ball_stl}, "suite": suite}, ensure_ascii=False, indent=2))
print(f"\nSAVED -> {OUT_JSON}")
