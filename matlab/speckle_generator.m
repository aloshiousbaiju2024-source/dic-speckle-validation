%% Synthetic speckle image generator for 2D DIC validation
% Generates a reference image plus N deformed images in which every speckle
% is rigidly shifted by a known amount per step. Because the true
% displacement is known exactly, the DIC output can be checked against it.
%
% NOTE: numSpeckles / radius / blur / noise are the tunable parameters.
% Two settings were used during the project:
%   v1: numSpeckles = 600,  radius = 3 (fixed),  blur = 0.8, noise = 2
%   v2: numSpeckles = 3000, radius = 2..5 (random), blur = 1.0, noise = 3
% Always measure the pattern you actually generated (see speckle_analysis.py).
% Requires the Image Processing Toolbox (imgaussfilt).

clc; clear; close all;

%% Parameters
imageSize        = [512, 512];
numSpeckles      = 3000;
speckleRadiusMin = 2;
speckleRadiusMax = 5;
blurSigma        = 1.0;
noiseLevel       = 3;
displacement_u   = 2;      % px per step in x
displacement_v   = 1;      % px per step in y
numImages        = 5;      % number of deformed images
margin           = 30;     % keep speckles away from the border

outputFolder = fullfile(getenv('USERPROFILE'), 'Documents', 'dic_images');
if ~exist(outputFolder, 'dir')
    mkdir(outputFolder);
end

%% Random speckle positions and sizes (fixed seed = reproducible)
rng(42);
x = randi([margin, imageSize(2) - margin], numSpeckles, 1);
y = randi([margin, imageSize(1) - margin], numSpeckles, 1);
r = speckleRadiusMin + (speckleRadiusMax - speckleRadiusMin) * rand(numSpeckles, 1);

%% Reference image
ref_img = createSpeckleImage(imageSize, x, y, r, blurSigma);
ref_img = imadd(ref_img, uint8(abs(noiseLevel * randn(imageSize))));
imwrite(ref_img, fullfile(outputFolder, 'Image_0000.png'));

%% Deformed images: rigid shift of k * (u, v) pixels
for k = 1:numImages
    def_img = createSpeckleImage(imageSize, x + k * displacement_u, ...
                                 y + k * displacement_v, r, blurSigma);
    def_img = imadd(def_img, uint8(abs(noiseLevel * randn(imageSize))));
    imwrite(def_img, fullfile(outputFolder, sprintf('Image_%04d.png', k)));
end

fprintf('Saved %d images to %s\n', numImages + 1, outputFolder);

%% Local function (must be at the end of a script file in older MATLAB versions)
function img = createSpeckleImage(imageSize, x, y, r, blurSigma)
    img = zeros(imageSize);
    [XX, YY] = meshgrid(1:imageSize(2), 1:imageSize(1));
    for i = 1:numel(x)
        mask = sqrt((XX - x(i)).^2 + (YY - y(i)).^2) <= r(i);
        img(mask) = 255;
    end
    img = uint8(imgaussfilt(img, blurSigma));
end
