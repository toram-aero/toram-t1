"""TC-2a three-grid GCI (Celik et al. 2008, J. Fluids Eng. 130, 078001), 5 Dec 2026.
Grid sizes: N = 7.63M / 23.45M / 77.83M cells, h = N^(-1/3). Values = mean of the last 1000 stage-2 iterations of the
final history.csv of each grid (coarse 4015 rows, medium restart 2630 rows, fine restart 2079 rows; read 5 Dec 2026 13:35 TRT,
all jobs finished). Fluctuation ranges over those 1000 it.: CD medium 311.7-312.1, fine 297.9-298.6 counts;
CMy medium -0.0923..-0.0915, fine -0.0921..-0.0902 (slow drift, not converged in the strict sense)."""
import numpy as np
N=np.array([77.83e6,23.45e6,7.63e6]); h=N**(-1/3)            # 1 = fine
r21,r32=h[1]/h[0],h[2]/h[1]
data={'CD [counts]':[298.14,311.90,338.31],'alpha [deg]':[1.1171,1.1009,1.1715],'CMy':[-0.09126,-0.09193,-0.08181]}
print(f'r21={r21:.3f} r32={r32:.3f}')
for k,(f1,f2,f3) in data.items():
    e21,e32=f2-f1,f3-f2; s=np.sign(e32/e21)
    if s<0: print(f'{k}: oscillatory convergence (e32/e21 = {e32/e21:.2f}); GCI by Celik formula not applicable'); continue
    p=1.0
    for _ in range(200):
        q=np.log((r21**p-s)/(r32**p-s)); p=abs(np.log(abs(e32/e21))+q)/np.log(r21)
    fext=(r21**p*f1-f2)/(r21**p-1); ea=abs((f1-f2)/f1); gci=1.25*ea/(r21**p-1)
    print(f'{k}: f1={f1} f2={f2} f3={f3}  p={p:.2f}  f_ext={fext:.4g}  e_a21={100*ea:.2f}%  GCI_fine={100*gci:.2f}%')
