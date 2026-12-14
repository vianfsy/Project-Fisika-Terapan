load 'data/percobaan_param.gp'

set terminal pdfcairo enhanced size 3.4in,2.5in font 'Times,8' linewidth 1
set encoding utf8
set decimalsign ','

c1 = '#257de0'; c2 = '#f47230'; c3 = '#00b894'
gaya = "set decimalsign ','; set border 3 lc rgb '#c2c2c2'; set xtics nomirror textcolor rgb '#666666'; set ytics nomirror textcolor rgb '#666666'; set grid ytics lc rgb '#e7e7e7'; set key textcolor rgb '#666666'"

reset
eval gaya
set output 'gambar/percobaan_waktu_vs_sudut.pdf'
set xlabel 'Sudut bidang miring θ (derajat)'
set ylabel 'Waktu tempuh t (s)'
set xrange [0:40]
set yrange [0:3.5]
set samples 300
set key top right
plot sqrt(2*L/(g*sin(x*pi/180)/(1+k1))) with lines lw 2 lc rgb c1 title 'Bola pejal (rumus)', \
     sqrt(2*L/(g*sin(x*pi/180)/(1+k2))) with lines lw 2 lc rgb c2 title 'Silinder pejal (rumus)', \
     sqrt(2*L/(g*sin(x*pi/180)/(1+k3))) with lines lw 2 lc rgb c3 title 'Cincin (rumus)', \
     'data/percobaan.dat' using (strcol(2) eq 'Bola_pejal' && $5==0 ? $1 : 1/0):6 with points pt 7 ps 0.8 lc rgb c1 title 'Percobaan', \
     'data/percobaan.dat' using (strcol(2) eq 'Silinder_pejal' && $5==0 ? $1 : 1/0):6 with points pt 5 ps 0.8 lc rgb c2 notitle, \
     'data/percobaan.dat' using (strcol(2) eq 'Cincin' && $5==0 ? $1 : 1/0):6 with points pt 9 ps 0.8 lc rgb c3 notitle, \
     'data/percobaan.dat' using ($5==1 ? $1 : 1/0):6 with points pt 2 ps 1.1 lw 1.5 lc rgb '#d63031' title 'Slip'
unset output

reset
eval gaya
set output 'gambar/percobaan_selisih.pdf'
set xlabel 'Sudut bidang miring θ (derajat)'
set ylabel 'Selisih t_{percobaan} − t_{rumus} (ms)'
set xrange [0:40]
set key top right
set arrow from 0,0 to 40,0 nohead lc rgb '#999999' lw 3 back
plot 'data/percobaan.dat' using (strcol(2) eq 'Bola_pejal' ? $1 : 1/0):(($6-$7)*1000) with points pt 7 ps 0.8 lc rgb c1 title 'Bola pejal', \
     'data/percobaan.dat' using (strcol(2) eq 'Silinder_pejal' ? $1 : 1/0):(($6-$7)*1000) with points pt 5 ps 0.8 lc rgb c2 title 'Silinder pejal', \
     'data/percobaan.dat' using (strcol(2) eq 'Cincin' ? $1 : 1/0):(($6-$7)*1000) with points pt 9 ps 0.8 lc rgb c3 title 'Cincin'
unset output
