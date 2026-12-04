# -*- coding: utf-8 -*-
"""
단락전류 및 단락전자력 계산 (pandapower, IEC 60909 / IEC 60865)
실행: python3.13 단락전자력_계산.py
아래 [입력값]만 바꿔 가며 결과를 비교해 보세요.
"""
import warnings
warnings.filterwarnings("ignore")
import math
import pandapower as pp
import pandapower.shortcircuit as sc

# ===================== [입력값] =====================
계통_단락용량_MVA = 500      # 한전 측 계통 단락용량
계통_RX비 = 0.1             # 계통 R/X
변압기_용량_MVA = 1.0
변압기_1차_kV = 22.9
변압기_2차_kV = 0.38
변압기_퍼센트Z = 6.0         # %Z
변압기_퍼센트R = 1.0         # %R (동손 비율)
도체_중심간격_m = 0.1         # 부스바 상간 중심거리 a [m]
지지점_간격_m = 1.0           # 지지애자 간격 l [m]
# ===================================================

net = pp.create_empty_network()
b_hv = pp.create_bus(net, vn_kv=변압기_1차_kV, name="고압측")
b_lv = pp.create_bus(net, vn_kv=변압기_2차_kV, name="저압측")
pp.create_ext_grid(net, b_hv, s_sc_max_mva=계통_단락용량_MVA, rx_max=계통_RX비)
pp.create_transformer_from_parameters(
    net, b_hv, b_lv, sn_mva=변압기_용량_MVA,
    vn_hv_kv=변압기_1차_kV, vn_lv_kv=변압기_2차_kV,
    vk_percent=변압기_퍼센트Z, vkr_percent=변압기_퍼센트R,
    pfe_kw=0, i0_percent=0)

sc.calc_sc(net, case="max", ip=True)   # 3상 단락, 최대 조건(c=1.1)

print("=" * 60)
print(" 3상 단락전류 계산 결과 (IEC 60909)")
print("=" * 60)
for i, row in net.res_bus_sc.iterrows():
    ik = row.ikss_ka
    ip = row.ip_ka
    kappa = ip / (math.sqrt(2) * ik)
    print(f"[{net.bus.name[i]}]  Ik\" = {ik:7.2f} kA   ip = {ip:7.2f} kA   κ = {kappa:.2f}")

# 저압 부스바 단락전자력 (IEC 60865 : 3상 중앙상 최대력)
ip_lv = net.res_bus_sc.ip_ka[b_lv] * 1000          # [A]
mu0_2pi = 2e-7                                       # μ0/2π
F = mu0_2pi * (math.sqrt(3) / 2) * ip_lv**2 * 지지점_간격_m / 도체_중심간격_m

print("-" * 60)
print(" 저압 부스바 단락전자력 (3상 중앙상, IEC 60865)")
print("   F = (μ0/2π)·(√3/2)·ip²·(l/a)")
print(f"   = 2×10⁻⁷ × 0.866 × ({ip_lv:,.0f})² × {지지점_간격_m}/{도체_중심간격_m}")
print(f"   = {F:,.0f} N  ( ≈ {F/9.8:,.0f} kgf )")
print("=" * 60)
print("※ 간격 a를 2배로 늘리면 F는 1/2, ip가 2배면 F는 4배 (ip² 비례)")
