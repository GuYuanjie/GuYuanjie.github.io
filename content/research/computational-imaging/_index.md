---
title: "Computational Imaging"
nativeTitle: "计算成像"
layout: direction
weight: 20
description: "I develop self-supervised methods for low-light microscopy. VALID recovers detail across planes of a 3D scan, and FAST denoises fluorescence movies during acquisition."
illustration:
  file: computational-imaging.webp
  alt: "A microscope with a low-light image and its clearer reconstruction."
relatedWork: fast
selectedPapers:
  - "10.1126/sciadv.ady9194"
  - "10.1038/s41467-025-64681-8"
  - "10.1364/ol.466050"
---

## VALID · Denoising a single volume {#valid}

A second, clean scan can be difficult to acquire when a specimen moves or the illumination budget is limited. VALID learns from a single noisy volume by sampling the same structures along different axes. We evaluated it on two- and three-photon microscopy, light-field microscopy and optical coherence tomography.

[Paper](https://doi.org/10.1126/sciadv.ady9194) · [Training and inference code](https://github.com/FDU-donglab/VALID) · [Experimental data](https://doi.org/10.5281/zenodo.19060196)

{{< valid-compare >}}

{{< research-figure "valid" >}}

## FAST · Denoising during acquisition {#fast}

Averaging neighboring frames can blur a short burst of neural activity. FAST uses nearby pixels and frames to train a lightweight denoiser. We compared the denoised optical voltage traces with electrophysiological recordings to check whether brief signals were preserved. On the GPU benchmark reported in the paper, FAST processed more than 1,000 frames per second. The software accepts both recorded movies and incoming frames.

[Paper](https://doi.org/10.1038/s41467-025-64681-8) · [FAST software](https://github.com/FDU-donglab/FAST) · [Imaging data](https://doi.org/10.5281/zenodo.15872025)

{{< fast-video >}}

{{< research-figure "fast" >}}

## Kindred-Nets · Low-light fluorescence {#kindred}

Lower excitation reduces bleaching but leaves fine structures dim. Kindred-Nets learns to recover the contrast of a higher-excitation image. A mixed fine-tuning strategy reduced the number of fluorescence images we needed for training.

[Paper](https://doi.org/10.1364/ol.466050) · [Code and examples](https://github.com/GuYuanjie/KindredNets)

{{< research-figure "kindred" >}}

## Deep-Gamma · Global fluorescence enhancement {#deep-gamma}

Brightening an entire fluorescence image can also amplify its background. Deep-Gamma uses features from across the image to estimate how strongly to enhance it. We compared the results with other enhancement methods on simulations and microscopy data. [Read the paper](https://doi.org/10.1364/ol.491500).

## Microscopy foundation models {#microscopy-foundation-models}

What does a model trained on everyday photographs learn that carries over to a microscope? Our perspective examines which features transfer across scales and how to test them on microscopy data. [Read the perspective](https://doi.org/10.1038/s44303-026-00200-8).
