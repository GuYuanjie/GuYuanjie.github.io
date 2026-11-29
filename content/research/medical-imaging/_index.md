---
title: "Intelligent Healthcare"
nativeTitle: "智能医疗"
layout: direction
weight: 30
overviewAnchor: ai-assisted-medical-imaging-and-diagnostics
description: "I work with collaborators to map tumor boundaries on MRI, characterize skin lesions with optical scans, and improve handheld retinal photographs."
illustration:
  file: intelligent-healthcare.webp
  alt: "A clinician examining a medical scan with a lesion outlined on the monitor."
relatedWork: segcofusion
selectedPapers:
  - "10.1109/jbhi.2023.3318131"
  - "10.1038/s41746-025-01634-x"
  - "10.1109/tim.2024.3522633"
---

## SegCoFusion · Multimodal MRI {#segcofusion}

Different MRI sequences reveal different features of a tumor. SegCoFusion combines those views while outlining the lesion. Features learned during segmentation guide the fusion step so that lesion detail is retained. [Read the SegCoFusion paper](https://doi.org/10.1109/jbhi.2023.3318131).

{{< segcofusion-views >}}

## Optical attenuation in skin lesions {#skin-oct}

In a study of skin lesions, we measured how quickly the optical coherence tomography (OCT) signal decays with depth. We combined maps of that attenuation with its statistical distribution to distinguish actinic keratosis, basal cell carcinoma and normal skin. Biopsy findings provided the reference diagnoses for the lesions. [Read the OCT study](https://doi.org/10.1038/s41746-025-01634-x).

{{< research-figure "skin" >}}

## Handheld retinal photography {#handheld-retinal-photography}

Portable fundus cameras can photograph the retina at the bedside, but uneven illumination can obscure detail. HFP-DUCE first assesses image quality, then enhances low-quality photographs with a lightweight model trained on unpaired images. [Read the handheld imaging study](https://doi.org/10.1109/tim.2024.3522633).
