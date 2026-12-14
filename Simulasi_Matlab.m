clear; clc; close all;

if exist('parameter.json', 'file')
    P = jsondecode(fileread('parameter.json'));
    g = P.g; L = P.panjang_lintasan_m; m = P.massa_kg; r = P.jari_jari_m;
    sudut = P.sudut_derajat(:)'; mu_s = P.mu_s; mu_k = P.mu_k;
    nama = fieldnames(P.bentuk)';
    k = cellfun(@(f) P.bentuk.(f), nama);
    nama = regexprep(nama, '([a-z])([A-Z])', '$1_${lower($2)}');
else
    g = 9.81; L = 2.0; m = 0.5; r = 0.04; sudut = [5 10 15]; mu_s = 0.30; mu_k = 0.25;
    nama = {'Bola_pejal', 'Silinder_pejal', 'Cincin'}; k = [0.4 0.5 1.0];
end
dt = 1e-4;
ambang_waktu   = 0.5;
ambang_energi  = 1e-3;
hasil = struct('uji', {}, 'lulus', {}, 'keterangan', {});

galat = zeros(numel(k), numel(sudut));
T_sim = galat; T_ana = galat;
for i = 1:numel(k)
    for j = 1:numel(sudut)
        [T_sim(i,j), ~] = simulasi(sudut(j), k(i), g, L, m, r, dt, mu_s, mu_k);
        a = g*sind(sudut(j))/(1 + k(i));
        T_ana(i,j) = sqrt(2*L/a);
        galat(i,j) = abs(T_sim(i,j) - T_ana(i,j))/T_ana(i,j)*100;
    end
end
fprintf('U1  Waktu tempuh (s): simulasi vs analitik\n');
for i = 1:numel(k)
    for j = 1:numel(sudut)
        fprintf('    %-16s %4.1f deg  sim %.4f  analitik %.4f  galat %.4f %%\n', ...
            strrep(nama{i}, '_', ' '), sudut(j), T_sim(i,j), T_ana(i,j), galat(i,j));
    end
end
hasil(end+1) = catat('U1 simulasi vs analitik', max(galat(:)) < ambang_waktu, ...
    sprintf('galat maks %.4f %% (ambang %.2f %%)', max(galat(:)), ambang_waktu));

dev = zeros(numel(k), 1);
for i = 1:numel(k)
    [~, tr] = simulasi(10, k(i), g, L, m, r, dt, mu_s, mu_k);
    I = k(i)*m*r^2;
    E = m*g*(L - tr.s)*sind(10) + 0.5*m*tr.v.^2 + 0.5*I*tr.w.^2;
    dev(i) = max(abs(E - E(1)))/E(1);
end
fprintf('U2  Penyimpangan energi relatif maks: %s\n', mat2str(dev', 3));
hasil(end+1) = catat('U2 kekekalan energi', max(dev) < ambang_energi, ...
    sprintf('penyimpangan maks %.2e (ambang %.0e)', max(dev), ambang_energi));

dts = [1e-2 5e-3 2e-3 1e-3 5e-4];
gl = zeros(size(dts));
a = g*sind(10)/(1 + 0.5); Tref = sqrt(2*L/a);
for n = 1:numel(dts)
    gl(n) = abs(simulasi(10, 0.5, g, L, m, r, dts(n), mu_s, mu_k) - Tref);
end
p = polyfit(log(dts), log(gl), 1);
orde = p(1);
fprintf('U3  Orde konvergensi (silinder, 10 deg): %.2f\n', orde);
hasil(end+1) = catat('U3 konvergensi orde 1', orde > 0.8 && orde < 1.3, ...
    sprintf('orde = %.2f (harapan sekitar 1 untuk Euler)', orde));

ok4 = true; ket4 = '';
for i = 1:numel(k)
    krit = atand(mu_s*(1 + k(i))/k(i));
    [~, ~, slipBawah] = simulasi(krit - 0.5, k(i), g, L, m, r, dt*10, mu_s, mu_k);
    [~, ~, slipAtas]  = simulasi(krit + 0.5, k(i), g, L, m, r, dt*10, mu_s, mu_k);
    ok4 = ok4 && ~slipBawah && slipAtas;
    ket4 = [ket4 sprintf('%s %.1f deg; ', strrep(nama{i}, '_', ' '), krit)]; %#ok<AGROW>
end
fprintf('U4  Sudut kritis: %s\n', ket4);
hasil(end+1) = catat('U4 sudut kritis', ok4, ket4);

fprintf('\n==== RINGKASAN UJI VALIDITAS ====\n');
for q = 1:numel(hasil)
    if isnan(hasil(q).lulus), st = 'LEWAT'; elseif hasil(q).lulus, st = 'LULUS'; else, st = 'GAGAL'; end
    fprintf('%-28s %-6s %s\n', hasil(q).uji, st, hasil(q).keterangan);
end

figure('Name', 'Uji validitas', 'Position', [100 100 1000 380]);
subplot(1, 2, 1);
for i = 1:numel(k)
    plot(sudut, T_ana(i,:), '-', 'LineWidth', 1.5); hold on;
    plot(sudut, T_sim(i,:), 'o');
end
xlabel('Sudut (derajat)'); ylabel('Waktu tempuh (s)'); grid on;
title('Garis: rumus, titik: simulasi');
legend(reshape([strrep(nama, '_', ' '); strcat(strrep(nama, '_', ' '), ' (sim)')], 1, []), 'Location', 'northeast');
subplot(1, 2, 2);
loglog(dts, gl, 'o-', 'LineWidth', 1.5); hold on;
loglog(dts, gl(1)*(dts/dts(1)), '--');
xlabel('Langkah waktu dt (s)'); ylabel('Galat waktu tempuh (s)'); grid on;
title(sprintf('Konvergensi, orde = %.2f', orde)); legend('simulasi', 'kemiringan 1', 'Location', 'southeast');

function [T, tr, slip] = simulasi(sudut, k, g, L, m, r, dt, mu_s, mu_k)
    th = deg2rad(sudut); I = k*m*r^2;
    slip = tan(th) > mu_s*(1 + k)/k;
    if slip
        N = m*g*cos(th); f = mu_k*N;
        a = g*sin(th) - f/m; alfa = f*r/I;
    else
        A = [m 0 1; 0 I -r; 1 -r 0];
        b = [m*g*sin(th); 0; 0];
        x = A\b; a = x(1); alfa = x(2);
    end
    n = ceil(sqrt(2*L/max(a, 1e-9))/dt) + 5;
    s = zeros(1, n); v = s; w = s; t = s;
    T = NaN;
    for i = 1:n-1
        v(i+1) = v(i) + a*dt;
        s(i+1) = s(i) + v(i)*dt;
        w(i+1) = w(i) + alfa*dt;
        t(i+1) = t(i) + dt;
        if isnan(T) && s(i+1) >= L
            T = t(i) + (L - s(i))/(s(i+1) - s(i))*dt;
            idx = i + 1; break;
        end
    end
    tr = struct('s', s(1:idx), 'v', v(1:idx), 'w', w(1:idx), 't', t(1:idx));
end

function h = catat(uji, lulus, ket)
    h = struct('uji', uji, 'lulus', lulus, 'keterangan', ket);
end
