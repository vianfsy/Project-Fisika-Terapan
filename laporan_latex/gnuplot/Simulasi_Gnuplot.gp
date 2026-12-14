load 'data/parameter.gp'

set terminal pdfcairo enhanced size 3.4in,2.5in font 'Times,8' linewidth 1
set encoding utf8
set decimalsign ','

c1 = '#257de0'
c2 = '#f47230'
c3 = '#00b894'
abu = '#666666'

gaya = "set decimalsign ','; set border 3 lc rgb '#c2c2c2'; set xtics nomirror textcolor rgb '#666666'; set ytics nomirror textcolor rgb '#666666'; set grid ytics lc rgb '#e7e7e7'; set key textcolor rgb '#666666'"

reset
eval gaya
set output 'gambar/grafik_1_percepatan_vs_sudut.pdf'
set xlabel 'Sudut bidang miring θ (derajat)'
set ylabel 'Percepatan a (m/s^2)'
set xrange [0:20]
set yrange [0:2.5]
set samples 200
set key top left
plot g*sin(x*pi/180)/(1+k1) with lines lw 2 lc rgb c1 title 'Bola pejal (k = 0,4)', \
     g*sin(x*pi/180)/(1+k2) with lines lw 2 lc rgb c2 title 'Silinder pejal (k = 0,5)', \
     g*sin(x*pi/180)/(1+k3) with lines lw 2 lc rgb c3 title 'Cincin (k = 1)', \
     'data/percepatan.dat' using 1:2 with points pt 7 ps 0.8 lc rgb c1 notitle, \
     'data/percepatan.dat' using 1:3 with points pt 5 ps 0.8 lc rgb c2 notitle, \
     'data/percepatan.dat' using 1:4 with points pt 9 ps 0.8 lc rgb c3 notitle
unset output

reset
eval gaya
set output 'gambar/grafik_2_waktu_tempuh.pdf'
set style data histograms
set style histogram clustered gap 1
set style fill solid 1.0 border lc rgb 'white'
set boxwidth 0.9
set xlabel 'Sudut bidang miring θ (derajat)'
set ylabel 'Waktu tempuh t (s)'
set yrange [0:3.6]
set key top right
plot 'data/waktu.dat' using 2:xtic(1) lc rgb c1 title 'Bola pejal', \
     '' using 3 lc rgb c2 title 'Silinder pejal', \
     '' using 4 lc rgb c3 title 'Cincin'
unset output

reset
eval gaya
set output 'gambar/grafik_3_energi_rotasi_translasi.pdf'
set linetype 1 lc rgb c1
set linetype 2 lc rgb c2
set linetype 3 lc rgb c3
set style fill solid 1.0 border lc rgb 'white'
set boxwidth 0.6
set xlabel 'Bentuk benda'
set ylabel 'Energi rotasi / energi total (%)'
set yrange [0:65]
set xrange [-0.6:2.6]
plot 'data/energi.dat' using 0:2:3:xtic(1) with boxes lc variable notitle, \
     '' using 0:($2+3):(sprintf('%.0f%%', $2)) with labels notitle
unset output

reset
eval gaya
set output 'gambar/grafik_4_konvergensi.pdf'
set logscale xy
set format x '10^{%L}'
set format y '10^{%L}'
set xlabel 'Langkah waktu Δt (s)'
set ylabel '|t_{sim} − t_{ana}| (s)'
set xrange [3e-5:2e-2]
set yrange [1e-5:1e-2]
set key bottom right
plot 'data/konvergensi.dat' using 1:3 with lines lw 6 lc rgb '#c2c2c2' title 'Acuan orde 1', \
     'data/konvergensi.dat' using 1:2 with linespoints lw 2 pt 7 ps 0.8 lc rgb c2 title 'Galat waktu tempuh'
unset output

reset
eval gaya
set output 'gambar/grafik_5_sudut_kritis.pdf'
set xlabel 'Koefisien gesek statis μ_s'
set ylabel 'Sudut kritis θ_{kritis} (derajat)'
set xrange [0.1:1]
set yrange [10:80]
set samples 200
set key top left
set arrow 1 from mus, graph 0 to mus, graph 1 nohead dt 3 lc rgb '#c2c2c2'
plot atan(x*(1+k1)/k1)*180/pi with lines lw 2 lc rgb c1 title 'Bola pejal (k = 0,4)', \
     atan(x*(1+k2)/k2)*180/pi with lines lw 2 lc rgb c2 title 'Silinder pejal (k = 0,5)', \
     atan(x*(1+k3)/k3)*180/pi with lines lw 2 lc rgb c3 title 'Cincin (k = 1)', \
     sudut_maks with lines dt 2 lw 1.5 lc rgb abu title 'Sudut uji maksimum'
unset output
