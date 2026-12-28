#!/usr/bin/env python3
"""
Iterative Q4 Plane-Stress SIMP Topology Optimization & Structural Verification Engine
Part of the Code Scaffold CAD Tools Skill (.skills/cad-tools)

Implements a zero-dependency finite element SIMP solver:
  - Exact bilinear Q4 plane-stress element stiffness matrix (nu = 0.3, 2x2 Gauss)
  - Jacobi-preconditioned Conjugate Gradient (PCG) linear solver for K(rho) * U = F
  - Spatial sensitivity filtering to suppress checkerboard artifacts
  - Optimality Criteria (OC) density update with Lagrange multiplier bisection
  - Real element Von Mises stress evaluation from strain-displacement (B * u_e)
  - FDM infill cellular scaling and layer-orientation anisotropy knockdown factors
  - Optional --auto-solve-fs mode that finds the minimum volume fraction meeting target FS
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
from typing import Any

SKILL_ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILES_PATH = SKILL_ROOT / "references" / "printer-profiles.json"

ORIENTATION_FACTORS = {
    "xy_flat": 1.0,
    "angled_45": 0.78,
    "z_upright": 0.55,
}

FALLBACK_MATERIALS = {
    "al10": {"id": "al10", "name": "AlSi10Mg Aluminum", "process": "DMLS", "yield_mpa": 270.0, "modulus_gpa": 70.0, "density_g_cm3": 2.67, "anisotropic": False, "z_factor": 0.95, "default_infill": 100},
    "ti64": {"id": "ti64", "name": "Titanium Ti-6Al-4V", "process": "DMLS", "yield_mpa": 880.0, "modulus_gpa": 114.0, "density_g_cm3": 4.43, "anisotropic": False, "z_factor": 0.96, "default_infill": 100},
    "pla": {"id": "pla", "name": "PLA+ (FDM)", "process": "FDM", "yield_mpa": 52.0, "modulus_gpa": 3.1, "density_g_cm3": 1.24, "anisotropic": True, "z_factor": 0.55, "default_infill": 35},
    "petg": {"id": "petg", "name": "PETG (FDM)", "process": "FDM", "yield_mpa": 46.0, "modulus_gpa": 2.1, "density_g_cm3": 1.27, "anisotropic": True, "z_factor": 0.58, "default_infill": 40},
}

FALLBACK_LOAD_CASES = {
    "cantilever_tip": {"id": "cantilever_tip", "name": "Cantilever Bracket", "default_load_n": 1800.0, "nx": 24, "ny": 10, "thickness_mm": 12.0, "domain_w_mm": 140.0, "domain_h_mm": 60.0},
    "mbb_beam": {"id": "mbb_beam", "name": "MBB Simply-Supported Beam", "default_load_n": 2400.0, "nx": 26, "ny": 10, "thickness_mm": 14.0, "domain_w_mm": 180.0, "domain_h_mm": 60.0},
    "suspension_arm": {"id": "suspension_arm", "name": "Suspension Control Arm", "default_load_n": 3200.0, "nx": 24, "ny": 12, "thickness_mm": 16.0, "domain_w_mm": 160.0, "domain_h_mm": 80.0},
    "l_bracket": {"id": "l_bracket", "name": "L-Bracket Gusset", "default_load_n": 1200.0, "nx": 20, "ny": 20, "thickness_mm": 10.0, "domain_w_mm": 110.0, "domain_h_mm": 110.0},
}


def load_catalog() -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    if PROFILES_PATH.exists():
        data = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))
        mats = {m["id"]: m for m in data.get("materials", [])}
        lcs = {lc["id"]: lc for lc in data.get("loadCases", [])}
        return mats or dict(FALLBACK_MATERIALS), lcs or dict(FALLBACK_LOAD_CASES)
    return dict(FALLBACK_MATERIALS), dict(FALLBACK_LOAD_CASES)


def q4_element_stiffness(nu: float = 0.3) -> tuple[list[list[float]], list[list[float]], list[list[float]]]:
    """Compute unit-thickness, unit-modulus Q4 square element stiffness matrix (8x8),
    plus center-point strain-displacement B (3x8) and plane-stress D (3x3)."""
    c = 1.0 / (1.0 - nu * nu)
    D = [
        [c, c * nu, 0.0],
        [c * nu, c, 0.0],
        [0.0, 0.0, c * (1.0 - nu) * 0.5],
    ]
    # Node order: (0:BL -1,-1), (1:BR +1,-1), (2:TR +1,+1), (3:TL -1,+1)
    # Unit square [0,1]x[0,1] -> Jacobian J = 0.5 * I, detJ = 0.25, invJ = 2 * I
    def b_matrix(xi: float, eta: float) -> list[list[float]]:
        dN_dxi = [-0.25 * (1 - eta), 0.25 * (1 - eta), 0.25 * (1 + eta), -0.25 * (1 + eta)]
        dN_deta = [-0.25 * (1 - xi), -0.25 * (1 + xi), 0.25 * (1 + xi), 0.25 * (1 - xi)]
        B = [[0.0] * 8 for _ in range(3)]
        for i in range(4):
            dN_dx = 2.0 * dN_dxi[i]
            dN_dy = 2.0 * dN_deta[i]
            B[0][2 * i] = dN_dx
            B[1][2 * i + 1] = dN_dy
            B[2][2 * i] = dN_dy
            B[2][2 * i + 1] = dN_dx
        return B

    gp = (-1.0 / math.sqrt(3.0), 1.0 / math.sqrt(3.0))
    KE = [[0.0] * 8 for _ in range(8)]
    for xi in gp:
        for eta in gp:
            B = b_matrix(xi, eta)
            # DB = D * B (3x8)
            DB = [[sum(D[r][k] * B[k][col] for k in range(3)) for col in range(8)] for r in range(3)]
            for i in range(8):
                for j in range(8):
                    KE[i][j] += 0.25 * (B[0][i] * DB[0][j] + B[1][i] * DB[1][j] + B[2][i] * DB[2][j])
    return KE, b_matrix(0.0, 0.0), D


def effective_material_props(material: dict[str, Any], infill_pct: float, orientation: str) -> dict[str, float]:
    infill = max(15.0, min(100.0, float(infill_pct)))
    inf_ratio = infill / 100.0
    orient_key = orientation if orientation in ORIENTATION_FACTORS else "xy_flat"
    orient_fac = ORIENTATION_FACTORS[orient_key]

    aniso = bool(material.get("anisotropic", False))
    if aniso:
        # Cellular infill knockdown plus interlayer orientation knockdown
        z_fac = float(material.get("z_factor", 0.55))
        eff_orient = 1.0 - (1.0 - orient_fac) * (1.0 - z_fac + 0.45)
        eff_orient = max(z_fac, min(1.0, eff_orient))
        modulus_scale = (inf_ratio ** 1.45) * (0.92 + 0.08 * eff_orient)
        yield_scale = (inf_ratio ** 1.20) * eff_orient
        density_scale = 0.22 + 0.78 * inf_ratio  # accounts for perimeters/shells
    else:
        modulus_scale = 1.0
        yield_scale = 1.0 if orient_key == "xy_flat" else max(float(material.get("z_factor", 0.92)), orient_fac + 0.12)
        density_scale = 1.0

    return {
        "effective_modulus_mpa": float(material["modulus_gpa"]) * 1000.0 * modulus_scale,
        "effective_yield_mpa": float(material["yield_mpa"]) * yield_scale,
        "effective_density_g_cm3": float(material["density_g_cm3"]) * density_scale,
        "infill_pct": infill,
        "orientation_factor": round(yield_scale / max(1e-6, (inf_ratio ** 1.20) if aniso else 1.0), 3),
    }


class SIMPTopologySolver:
    """Pure-Python 2D Q4 Plane-Stress SIMP Topology Optimization Solver."""

    def __init__(
        self,
        load_case_id: str = "cantilever_tip",
        material_id: str = "al10",
        volume_fraction: float = 0.45,
        load_n: float | None = None,
        target_fs: float = 1.5,
        infill_pct: float | None = None,
        orientation: str = "xy_flat",
        filter_radius: float = 1.5,
        penal: float = 3.0,
        iterations: int = 24,
        nx: int | None = None,
        ny: int | None = None,
    ) -> None:
        mats, lcs = load_catalog()
        self.material = mats.get(material_id, mats.get("al10", next(iter(mats.values()))))
        self.load_case = lcs.get(load_case_id, lcs.get("cantilever_tip", next(iter(lcs.values()))))
        self.volume_fraction = max(0.20, min(0.90, float(volume_fraction)))
        self.load_n = float(load_n if load_n is not None else self.load_case["default_load_n"])
        self.target_fs = max(1.0, float(target_fs))
        self.infill_pct = float(infill_pct if infill_pct is not None else self.material.get("default_infill", 100))
        self.orientation = orientation if orientation in ORIENTATION_FACTORS else "xy_flat"
        self.filter_radius = max(1.0, min(3.5, float(filter_radius)))
        self.penal = max(1.5, min(4.0, float(penal)))
        self.iterations = max(4, min(45, int(iterations)))
        self.nx = int(nx if nx is not None else self.load_case["nx"])
        self.ny = int(ny if ny is not None else self.load_case["ny"])
        self.thickness_mm = float(self.load_case["thickness_mm"])
        self.domain_w_mm = float(self.load_case["domain_w_mm"])
        self.domain_h_mm = float(self.load_case["domain_h_mm"])
        self.elem_size_mm = self.domain_w_mm / self.nx

        self.props = effective_material_props(self.material, self.infill_pct, self.orientation)
        self.E0 = self.props["effective_modulus_mpa"]  # N/mm^2
        self.Emin = 1e-4 * self.E0
        self.KE0, self.B0, self.D0 = q4_element_stiffness(nu=0.3)

        self.nelem = self.nx * self.ny
        self.nnodes = (self.nx + 1) * (self.ny + 1)
        self.ndof = 2 * self.nnodes

        self.edof = self._build_edof()
        self.passive_void = self._build_passive_void()
        self.fixed_dofs, self.force = self._build_boundary_conditions()
        self.free_mask = [True] * self.ndof
        for d in self.fixed_dofs:
            self.free_mask[d] = False
        self.filter_neighbors = self._build_filter_neighbors()

    def _node_idx(self, ix: int, iy: int) -> int:
        # iy=0 at top, iy=ny at bottom
        return ix * (self.ny + 1) + iy

    def _build_edof(self) -> list[list[int]]:
        edof = []
        for ex in range(self.nx):
            for ey in range(self.ny):
                n0 = self._node_idx(ex, ey + 1)       # BL
                n1 = self._node_idx(ex + 1, ey + 1)   # BR
                n2 = self._node_idx(ex + 1, ey)       # TR
                n3 = self._node_idx(ex, ey)           # TL
                edof.append([2 * n0, 2 * n0 + 1, 2 * n1, 2 * n1 + 1, 2 * n2, 2 * n2 + 1, 2 * n3, 2 * n3 + 1])
        return edof

    def _build_passive_void(self) -> list[bool]:
        void = [False] * self.nelem
        if self.load_case["id"] == "l_bracket":
            cut_x = int(round(self.nx * 0.40))
            cut_y = int(round(self.ny * 0.60))
            for ex in range(self.nx):
                for ey in range(self.ny):
                    if ex >= cut_x and ey < cut_y:
                        void[ex * self.ny + ey] = True
        return void

    def _build_boundary_conditions(self) -> tuple[set[int], list[float]]:
        lc = self.load_case["id"]
        fixed: set[int] = set()
        F = [0.0] * self.ndof
        # Coordinate convention: +y is UP, so downward load is negative Fy
        if lc == "mbb_beam":
            for iy in range(self.ny + 1):
                fixed.add(2 * self._node_idx(0, iy))  # symmetry X=0
            fixed.add(2 * self._node_idx(self.nx, self.ny) + 1)  # roller right-bottom
            F[2 * self._node_idx(0, 0) + 1] = -self.load_n * 0.5
        elif lc == "suspension_arm":
            for iy in (0, 1, self.ny - 1, self.ny):
                if 0 <= iy <= self.ny:
                    n = self._node_idx(0, iy)
                    fixed.add(2 * n)
                    fixed.add(2 * n + 1)
            mid_y = self.ny // 2
            F[2 * self._node_idx(self.nx, mid_y) + 1] = -self.load_n
        elif lc == "l_bracket":
            cut_x = int(round(self.nx * 0.40))
            for ix in range(cut_x + 1):
                n = self._node_idx(ix, 0)
                fixed.add(2 * n)
                fixed.add(2 * n + 1)
            load_y = min(self.ny, int(round(self.ny * 0.64)))
            F[2 * self._node_idx(self.nx, load_y) + 1] = -self.load_n
        else:  # cantilever_tip
            for iy in range(self.ny + 1):
                n = self._node_idx(0, iy)
                fixed.add(2 * n)
                fixed.add(2 * n + 1)
            F[2 * self._node_idx(self.nx, self.ny) + 1] = -self.load_n
        return fixed, F

    def _build_filter_neighbors(self) -> list[list[tuple[int, float]]]:
        r = self.filter_radius
        ri = int(math.ceil(r))
        nbrs: list[list[tuple[int, float]]] = [[] for _ in range(self.nelem)]
        for ex in range(self.nx):
            for ey in range(self.ny):
                e = ex * self.ny + ey
                x0 = max(0, ex - ri)
                x1 = min(self.nx - 1, ex + ri)
                y0 = max(0, ey - ri)
                y1 = min(self.ny - 1, ey + ri)
                row = []
                for ix in range(x0, x1 + 1):
                    for iy in range(y0, y1 + 1):
                        d = math.hypot(ex - ix, ey - iy)
                        if d < r:
                            row.append((ix * self.ny + iy, r - d))
                nbrs[e] = row
        return nbrs

    def _solve_pcg(self, ke_scales: list[float], u_init: list[float] | None = None, tol: float = 1e-4, max_iter: int = 450) -> list[float]:
        n = self.ndof
        edof = self.edof
        KE0 = self.KE0
        free = self.free_mask
        F = self.force

        # Jacobi preconditioner diagonal
        diag = [0.0] * n
        for e, s in enumerate(ke_scales):
            ed = edof[e]
            for i in range(8):
                diag[ed[i]] += s * KE0[i][i]
        inv_diag = [1.0 / d if (free[i] and d > 1e-18) else 0.0 for i, d in enumerate(diag)]

        def matvec(v: list[float]) -> list[float]:
            out = [0.0] * n
            for e, s in enumerate(ke_scales):
                ed = edof[e]
                ve0 = v[ed[0]]; ve1 = v[ed[1]]; ve2 = v[ed[2]]; ve3 = v[ed[3]]
                ve4 = v[ed[4]]; ve5 = v[ed[5]]; ve6 = v[ed[6]]; ve7 = v[ed[7]]
                for i in range(8):
                    row = KE0[i]
                    out[ed[i]] += s * (
                        row[0] * ve0 + row[1] * ve1 + row[2] * ve2 + row[3] * ve3 +
                        row[4] * ve4 + row[5] * ve5 + row[6] * ve6 + row[7] * ve7
                    )
            for i in range(n):
                if not free[i]:
                    out[i] = 0.0
            return out

        u = list(u_init) if u_init is not None else [0.0] * n
        for i in range(n):
            if not free[i]:
                u[i] = 0.0

        ku = matvec(u)
        r = [F[i] - ku[i] if free[i] else 0.0 for i in range(n)]
        z = [inv_diag[i] * r[i] for i in range(n)]
        p = list(z)
        rz_old = sum(r[i] * z[i] for i in range(n))
        f_norm2 = sum(F[i] * F[i] for i in range(n) if free[i]) or 1.0
        tol2 = (tol * tol) * f_norm2

        for _ in range(max_iter):
            if sum(r[i] * r[i] for i in range(n)) <= tol2:
                break
            ap = matvec(p)
            pap = sum(p[i] * ap[i] for i in range(n))
            if abs(pap) < 1e-24:
                break
            alpha = rz_old / pap
            for i in range(n):
                u[i] += alpha * p[i]
                r[i] -= alpha * ap[i]
            rz_new = 0.0
            for i in range(n):
                zi = inv_diag[i] * r[i]
                z[i] = zi
                rz_new += r[i] * zi
            beta = rz_new / (rz_old or 1e-24)
            for i in range(n):
                p[i] = z[i] + beta * p[i]
            rz_old = rz_new
        return u

    def _element_stress_vm(self, ue: list[float], rho_e: float) -> float:
        # Scale B by 1/elem_size to get physical strain from mm displacements
        inv_h = 1.0 / self.elem_size_mm
        B = self.B0
        eps = [
            inv_h * sum(B[r][j] * ue[j] for j in range(8))
            for r in range(3)
        ]
        # Solid stress in active elements scaled softly by relaxed SIMP factor (rho^0.5)
        D = self.D0
        eff_E = self.E0 * (rho_e ** 0.5)
        sx = eff_E * (D[0][0] * eps[0] + D[0][1] * eps[1])
        sy = eff_E * (D[1][0] * eps[0] + D[1][1] * eps[1])
        txy = eff_E * (D[2][2] * eps[2])
        return math.sqrt(max(0.0, sx * sx - sx * sy + sy * sy + 3.0 * txy * txy))

    def solve(self) -> dict[str, Any]:
        active_indices = [i for i, v in enumerate(self.passive_void) if not v]
        n_active = len(active_indices)
        rho = [0.001 if self.passive_void[i] else self.volume_fraction for i in range(self.nelem)]
        u = [0.0] * self.ndof
        compliance_history: list[float] = []
        stress_vm = [0.0] * self.nelem
        p_exp = self.penal
        t_mm = self.thickness_mm

        for it in range(self.iterations):
            ke_scales = [(self.Emin + (rho[e] ** p_exp) * (self.E0 - self.Emin)) * t_mm for e in range(self.nelem)]
            u = self._solve_pcg(ke_scales, u_init=u, tol=5e-4 if it < self.iterations - 1 else 1e-4, max_iter=260 if it < self.iterations - 1 else 450)

            comp = 0.0
            dc = [0.0] * self.nelem
            for e in range(self.nelem):
                ed = self.edof[e]
                ue = [u[idx] for idx in ed]
                ce = 0.0
                for i in range(8):
                    row = self.KE0[i]
                    ce += ue[i] * (
                        row[0] * ue[0] + row[1] * ue[1] + row[2] * ue[2] + row[3] * ue[3] +
                        row[4] * ue[4] + row[5] * ue[5] + row[6] * ue[6] + row[7] * ue[7]
                    )
                if not self.passive_void[e]:
                    comp += ke_scales[e] * ce
                    dc[e] = -p_exp * (rho[e] ** (p_exp - 1.0)) * (self.E0 - self.Emin) * t_mm * ce
                if it == self.iterations - 1:
                    stress_vm[e] = self._element_stress_vm(ue, rho[e]) if rho[e] >= 0.35 and not self.passive_void[e] else 0.0

            compliance_history.append(round(comp, 4))
            if it == self.iterations - 1:
                break

            # Spatial sensitivity filter
            dcn = [0.0] * self.nelem
            for e in active_indices:
                num = 0.0
                den = 0.0
                for nb, w in self.filter_neighbors[e]:
                    if not self.passive_void[nb]:
                        num += w * rho[nb] * dc[nb]
                        den += w
                dcn[e] = num / (max(1e-3, rho[e]) * max(1e-9, den))

            # Optimality Criteria bisection
            l1, l2 = 1e-9, 1e9
            move = 0.20
            target_sum = self.volume_fraction * n_active
            rho_new = list(rho)
            for _ in range(42):
                if (l2 - l1) / (l1 + l2) < 1e-4:
                    break
                lmid = 0.5 * (l1 + l2)
                total = 0.0
                for e in active_indices:
                    val = rho[e] * math.sqrt(max(0.0, -dcn[e] / lmid))
                    lo = max(0.001, rho[e] - move)
                    hi = min(1.0, rho[e] + move)
                    rn = max(lo, min(hi, val))
                    rho_new[e] = rn
                    total += rn
                if total > target_sum:
                    l1 = lmid
                else:
                    l2 = lmid
            rho = rho_new

        # Ignore artificial point-load singularity corner by taking 98th percentile stress of solid elements
        solid_stresses = sorted(s for e, s in enumerate(stress_vm) if rho[e] >= 0.35 and not self.passive_void[e])
        if solid_stresses:
            p98_idx = min(len(solid_stresses) - 1, int(len(solid_stresses) * 0.98))
            peak_stress = solid_stresses[p98_idx]
            max_raw_stress = solid_stresses[-1]
        else:
            peak_stress = 0.0
            max_raw_stress = 0.0

        eff_yield = self.props["effective_yield_mpa"]
        fs = eff_yield / max(1e-3, peak_stress)
        fs = round(min(25.0, fs), 2)
        max_disp = max((math.hypot(u[2 * i], u[2 * i + 1]) for i in range(self.nnodes)), default=0.0)

        active_vf = sum(rho[e] for e in active_indices) / max(1, n_active)
        elem_vol_cm3 = (self.elem_size_mm * self.elem_size_mm * self.thickness_mm) / 1000.0
        initial_vol_cm3 = elem_vol_cm3 * n_active
        initial_mass_g = initial_vol_cm3 * self.props["effective_density_g_cm3"]
        opt_mass_g = initial_mass_g * active_vf
        mass_reduction_pct = (1.0 - active_vf) * 100.0

        if fs >= self.target_fs:
            verdict = "PASS"
            verdict_msg = f"Computed FS {fs:.2f} meets target FS {self.target_fs:.2f} at {active_vf * 100:.1f}% volume fraction."
        elif fs >= 1.1:
            verdict = "WARN"
            verdict_msg = f"Computed FS {fs:.2f} is below target FS {self.target_fs:.2f}. Increase volume fraction or switch alloy/orientation."
        else:
            verdict = "FAIL"
            verdict_msg = f"Overload risk: computed FS {fs:.2f} (< 1.10). Part is predicted to yield under {self.load_n:.0f} N."

        # Row-major [ny][nx] grids (iy=0 top row)
        density_grid = [[round(rho[ex * self.ny + ey], 3) for ex in range(self.nx)] for ey in range(self.ny)]
        stress_grid = [[round(stress_vm[ex * self.ny + ey], 2) for ex in range(self.nx)] for ey in range(self.ny)]

        return {
            "load_case": self.load_case["id"],
            "load_case_name": self.load_case["name"],
            "material_id": self.material["id"],
            "material_name": self.material["name"],
            "process": self.material["process"],
            "nx": self.nx,
            "ny": self.ny,
            "domain_w_mm": self.domain_w_mm,
            "domain_h_mm": self.domain_h_mm,
            "thickness_mm": self.thickness_mm,
            "load_n": self.load_n,
            "target_fs": self.target_fs,
            "volume_fraction_target": round(self.volume_fraction, 3),
            "volume_fraction_actual": round(active_vf, 3),
            "infill_pct": self.infill_pct,
            "orientation": self.orientation,
            "filter_radius": self.filter_radius,
            "iterations": self.iterations,
            "initial_mass_g": round(initial_mass_g, 1),
            "optimized_mass_g": round(opt_mass_g, 1),
            "mass_reduction_pct": round(mass_reduction_pct, 1),
            "effective_yield_mpa": round(eff_yield, 1),
            "effective_modulus_mpa": round(self.E0, 1),
            "peak_stress_mpa": round(peak_stress, 1),
            "raw_max_stress_mpa": round(max_raw_stress, 1),
            "factor_of_safety": fs,
            "max_deflection_mm": round(max_disp, 3),
            "verdict": verdict,
            "verdict_message": verdict_msg,
            "compliance_initial": compliance_history[0] if compliance_history else 0.0,
            "compliance_final": compliance_history[-1] if compliance_history else 0.0,
            "compliance_history": compliance_history,
            "density_grid": density_grid,
            "stress_grid": stress_grid,
            "caveats": [
                "2D plane-stress SIMP linear-elastic estimate (single-part scope; 98th percentile stress suppresses corner singularity).",
                "Does not model dynamic impact, buckling, fatigue, joint friction, or temperature creep.",
                "FDM estimates apply cellular infill and layer-orientation knockdowns; verify safety-critical parts physically.",
            ],
        }


def auto_solve_for_fs(
    load_case_id: str,
    material_id: str,
    load_n: float,
    target_fs: float,
    infill_pct: float | None = None,
    orientation: str = "xy_flat",
    filter_radius: float = 1.5,
    iterations: int = 18,
    nx: int | None = None,
    ny: int | None = None,
) -> dict[str, Any]:
    """Raise volume fraction until computed Factor of Safety meets target_fs (or cap at 0.90)."""
    best: dict[str, Any] | None = None
    vf_candidates = [0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.90]
    for vf in vf_candidates:
        solver = SIMPTopologySolver(
            load_case_id=load_case_id,
            material_id=material_id,
            volume_fraction=vf,
            load_n=load_n,
            target_fs=target_fs,
            infill_pct=infill_pct,
            orientation=orientation,
            filter_radius=filter_radius,
            iterations=iterations,
            nx=nx,
            ny=ny,
        )
        res = solver.solve()
        best = res
        if res["factor_of_safety"] >= target_fs:
            res["auto_solved"] = True
            return res
    assert best is not None
    best["auto_solved"] = True
    return best


def format_report(data: dict[str, Any]) -> str:
    lines = [
        "=" * 72,
        "  Code Scaffold SIMP Topology Optimization : Structural Report",
        "=" * 72,
        f"* Load Case               : {data['load_case_name']} ({data['nx']}x{data['ny']} Q4 mesh, {data['domain_w_mm']:.0f}x{data['domain_h_mm']:.0f}x{data['thickness_mm']:.0f} mm)",
        f"* Material / Process      : {data['material_name']} [{data['process']}]",
        f"* Infill / Orientation    : {data['infill_pct']:.0f}% infill | {data['orientation']}",
        f"* Applied Service Load    : {data['load_n']:.0f} N",
        f"* Volume Fraction         : {data['volume_fraction_actual'] * 100:.1f}% (target {data['volume_fraction_target'] * 100:.1f}%)",
        f"* Mass Reduction          : -{data['mass_reduction_pct']:.1f}% ({data['initial_mass_g']} g -> {data['optimized_mass_g']} g)",
        f"* Compliance Convergence  : {data['compliance_initial']:.2f} -> {data['compliance_final']:.2f} ({data['iterations']} iterations)",
        f"* Factor of Safety (FS)   : {data['factor_of_safety']:.2f} vs target {data['target_fs']:.2f} [{data['verdict']}]",
        f"* Peak Von Mises Stress   : {data['peak_stress_mpa']:.1f} MPa (eff. yield: {data['effective_yield_mpa']:.1f} MPa)",
        f"* Max Elastic Deflection  : {data['max_deflection_mm']:.3f} mm",
        f"* Verdict                 : {data['verdict_message']}",
        f"* Caveat                  : {data['caveats'][0]}",
        "=" * 72,
    ]
    return "\n".join(lines)


def run_self_test() -> int:
    print("[topo_engine] Running Q4 SIMP self-tests...")
    s1 = SIMPTopologySolver("cantilever_tip", "al10", volume_fraction=0.45, load_n=1800, iterations=14, nx=18, ny=8)
    r1 = s1.solve()
    assert r1["compliance_final"] < r1["compliance_initial"], f"Compliance did not drop: {r1['compliance_initial']} -> {r1['compliance_final']}"
    assert abs(r1["volume_fraction_actual"] - 0.45) <= 0.02, f"VF drift: {r1['volume_fraction_actual']}"
    print(f"  [OK] Convergence: compliance {r1['compliance_initial']} -> {r1['compliance_final']}, VF={r1['volume_fraction_actual']}")

    r_high = SIMPTopologySolver("cantilever_tip", "al10", volume_fraction=0.45, load_n=3600, iterations=14, nx=18, ny=8).solve()
    assert r_high["factor_of_safety"] < r1["factor_of_safety"], "Higher load must reduce FS"
    print(f"  [OK] Load scaling: FS {r1['factor_of_safety']} (1800N) -> {r_high['factor_of_safety']} (3600N)")

    r_xy = SIMPTopologySolver("cantilever_tip", "pla", volume_fraction=0.50, load_n=120, infill_pct=40, orientation="xy_flat", iterations=8, nx=14, ny=6).solve()
    r_z = SIMPTopologySolver("cantilever_tip", "pla", volume_fraction=0.50, load_n=120, infill_pct=40, orientation="z_upright", iterations=8, nx=14, ny=6).solve()
    assert r_z["effective_yield_mpa"] < r_xy["effective_yield_mpa"], "Z-upright FDM must reduce effective yield"
    print(f"  [OK] FDM anisotropy: XY yield={r_xy['effective_yield_mpa']} MPa > Z yield={r_z['effective_yield_mpa']} MPa")

    r_auto = auto_solve_for_fs("cantilever_tip", "al10", load_n=1800, target_fs=1.5, iterations=10, nx=16, ny=8)
    assert r_auto["verdict"] == "PASS" and r_auto["factor_of_safety"] >= 1.5, f"Auto-solve failed: {r_auto}"
    print(f"  [OK] Auto-solve FS>=1.5 achieved PASS at VF={r_auto['volume_fraction_actual']} (FS={r_auto['factor_of_safety']})")
    print("[topo_engine] ALL SELF-TESTS PASSED.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Code Scaffold Q4 SIMP Topology Optimization Solver")
    parser.add_argument("--load-case", default="cantilever_tip", help="Load case ID (cantilever_tip, mbb_beam, suspension_arm, l_bracket)")
    parser.add_argument("--material", default="al10", help="Material ID from references/printer-profiles.json")
    parser.add_argument("--volume-fraction", type=float, default=0.45, help="Target solid volume fraction (0.20 to 0.90)")
    parser.add_argument("--load", type=float, default=None, help="Applied load in Newtons")
    parser.add_argument("--target-fs", type=float, default=1.5, help="Required minimum Factor of Safety")
    parser.add_argument("--infill", type=float, default=None, help="FDM infill percentage (15 to 100)")
    parser.add_argument("--orientation", choices=list(ORIENTATION_FACTORS.keys()), default="xy_flat", help="Print build orientation")
    parser.add_argument("--filter-radius", type=float, default=1.5, help="Sensitivity filter radius in elements")
    parser.add_argument("--iterations", type=int, default=20, help="SIMP optimization iterations")
    parser.add_argument("--auto-solve-fs", action="store_true", help="Automatically raise Vf until computed FS >= target-fs")
    parser.add_argument("--json", action="store_true", help="Emit JSON output including density & stress grids")
    parser.add_argument("--self-test", action="store_true", help="Run solver verification self-tests")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    if args.auto_solve_fs:
        mats, lcs = load_catalog()
        lc = lcs.get(args.load_case, lcs["cantilever_tip"])
        data = auto_solve_for_fs(
            load_case_id=args.load_case,
            material_id=args.material,
            load_n=args.load if args.load is not None else float(lc["default_load_n"]),
            target_fs=args.target_fs,
            infill_pct=args.infill,
            orientation=args.orientation,
            filter_radius=args.filter_radius,
            iterations=args.iterations,
        )
    else:
        solver = SIMPTopologySolver(
            load_case_id=args.load_case,
            material_id=args.material,
            volume_fraction=args.volume_fraction,
            load_n=args.load,
            target_fs=args.target_fs,
            infill_pct=args.infill,
            orientation=args.orientation,
            filter_radius=args.filter_radius,
            iterations=args.iterations,
        )
        data = solver.solve()

    if args.json:
        print(json.dumps(data, indent=2))
    else:
        print(format_report(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
