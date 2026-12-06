"""TC-2b (Ma 0.78, CL 0.5, Re_MAC 21.95e6) three-grid GCI (Celik et al. 2008, J. Fluids Eng. 130, 078001), 6 Dec 2026.
Grid sizes N = 8.73M / 27.56M / 90.42M cells (prisms + tetrahedra from the 10_mesh logs: coarse 7.426M + 1.303M,
medium 24.91M + 2.65M, fine 84.73M + 5.69M), h = N^(-1/3). Values = mean of the last 1000 stage-2 iterations of the
final history.csv (read 6 Dec 2026 21:53 TRT, all jobs finished). Ranges over those 1000 it.: CD medium 287.6-287.9,
fine 272.2-272.8 counts; CMy medium -0.0977..-0.0973, fine -0.1005..-0.0998 (slow drift, as in TC-2a).
alpha: medium and fine agree to 0.0004 deg, so the observed order p is ill-conditioned (not meaningful)."""
import numpy as np
N=np.array([84.73e6+5.69e6, 24.91e6+2.65e6, 7.426e6+1.303e6]); h=N**(-1/3)            # 1 = fine
r21,r32=h[1]/h[0],h[2]/h[1]
data={'CD [counts]':[272.51,287.73,317.38],'alpha [deg]':[1.0141,1.0145,1.0992],'CMy':[-0.10017,-0.09750,-0.08590]}
print(f'r21={r21:.3f} r32={r32:.3f}')
for k,(f1,f2,f3) in data.items():
    e21,e32=f2-f1,f3-f2; s=np.sign(e32/e21)
    if s<0: print(f'{k}: oscillatory convergence (e32/e21 = {e32/e21:.2f}); GCI by Celik formula not applicable'); continue
    p=1.0
    for _ in range(200):
        q=np.log((r21**p-s)/(r32**p-s)); p=abs(np.log(abs(e32/e21))+q)/np.log(r21)
    fext=(r21**p*f1-f2)/(r21**p-1); ea=abs((f1-f2)/f1); gci=1.25*ea/(r21**p-1)
    print(f'{k}: f1={f1} f2={f2} f3={f3}  p={p:.2f}  f_ext={fext:.4g}  e_a21={100*ea:.2f}%  GCI_fine={100*gci:.2f}%')
