% Regenerate the mel-spectrogram R^2 values of Participants 2-9, rows 4-23 of sheet figS4 in Source data 1
% of Li, Guo, Zhang, Chang & Li, "High-fidelity neural speech reconstruction through an efficient
% acoustic-linguistic dual-pathway framework", eLife 14 (2026), https://doi.org/10.7554/eLife.109400,
% from MATLAB's seeded random stream.  Runs in MATLAB and in GNU Octave.
%
%   rng(42); Z = randn(20, 8);          % column j = Participant j+1
%   25%   : mean(P1) + std(P1)*Z         (P1 = Participant1 column, rows 4-23, sample SD)
%   50%   : 0.66168  + 0.050456866411*Z
%   75%   : 0.720865 + 0.060422453784*Z
%
% 24 of the 480 cells hold other values (list below) and are not claimed.  Cells are printed to 9 decimals.
%
% MATLAB: rng(42); randn is MATLAB's own.  Octave's randn is a different algorithm, so there the same
% Mersenne Twister state (mt19937_seed42_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

csvfile = 'eLife-2026-PMC12962650-10.7554--elife.109400-neural-speech-reconstruction.csv';
M = dlmread(csvfile, ',', 1, 2);       % skips the header row and the two text columns (metric, sheet_row)
mel = M(1:60, :);                      % melspec r2 block: sheet rows 4-63, 27 columns
p1 = mel(1:20, 1);                     % Participant1, 25%, rows 4-23

if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(160, 'mt19937_seed42_state.txt');
else
  rng(42);
  z = randn(160, 1);
end
Z = reshape(z, 20, 8);

a = [mean(p1), 0.66168, 0.720865];
b = [std(p1), 0.050456866411, 0.060422453784];
first = [1, 10, 19];                   % column of Participant1 in each condition
conds = {'25%', '50%', '75%'};

% condition, participant, sheet row of the cells that do not reproduce
other = [1 2 6; 1 2 16; 1 4 17; 1 5 8; 1 6 12; 1 6 16; 1 6 21; 1 8 10; 1 8 17; ...
         2 2 12; 2 3 6; 2 3 17; 2 6 9; 2 6 12; 2 6 17; 2 7 18; 2 8 16; 2 9 16; ...
         3 2 10; 3 4 12; 3 4 14; 3 6 21; 3 8 12; 3 9 9];

tol = 5e-10 + 1e-12;
nclaimed = 0; nok = 0; nother = 0;
for k = 1:3
  for p = 2:9
    for i = 1:20
      r = i + 3;                       % sheet row
      pub = mel(r - 3, first(k) + p - 1);
      gen = a(k) + b(k) * Z(i, p - 1);
      if any(other(:,1) == k & other(:,2) == p & other(:,3) == r)
        nother = nother + 1;
      else
        nclaimed = nclaimed + 1;
        if abs(pub - gen) <= tol, nok = nok + 1; end
      end
    end
  end
end
printf('%d of %d claimed cells reproduced at the printed precision (9 decimals); %d further cells of the 3 x 20 x 8 window are listed in not_reproduced.csv\n', nok, nclaimed, nother);
