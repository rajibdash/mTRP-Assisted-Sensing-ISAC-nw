# Paper Summary

## Title / citation

**Multi-TRP Assisted UAV Detection in 3GPP 5G-Advanced ISAC Network**  
Neeraj Varshney, Steve Blandino, Jian Wang, Anuraag Bodi, Camillo Gentile, and Nada Golmie.  
arXiv:2604.26113v2, 7 pages. DOI: <https://doi.org/10.48550/arXiv.2604.26113>

## High-level summary

The paper studies how multiple transmission-reception points (TRPs) in a 3GPP 5G-Advanced integrated sensing and communications (ISAC) network can improve the detection and localization of unmanned aerial vehicles (UAVs). It presents a multi-TRP sensing and fusion concept and evaluates it in a system-level 3GPP NR scenario. The reported results show that cooperation among TRPs can substantially reduce missed detections and false alarms while improving position and velocity estimates.

## Problem addressed

A single TRP has limited angular coverage and can suffer from blockage or an unfavorable observation geometry. These limitations are especially important for three-dimensional UAV detection, where reliable horizontal position, altitude, and velocity estimates are needed.

## Proposed approach / system concept

- A multi-TRP monostatic sensing framework based on 3GPP NR and a CP-OFDM sensing waveform.
- A seven-site hexagonal macro-cell layout with three 120-degree sectors per site, for 21 TRPs in total.
- Co-located transmit and receive uniform rectangular antenna arrays at each TRP.
- Per-TRP processing consisting of channel estimation, range and Doppler processing, static-clutter suppression, CFAR detection, and angle estimation.
- Fusion of detections through spatial clustering and a voting threshold requiring support from multiple distinct TRPs.
- Position estimation using SNR-weighted averaging and velocity estimation from the TRPs' radial-velocity measurements.

## Main takeaways / contributions

- Multi-TRP assistance improves detection reliability compared with relying on an individual TRP.
- The study reports that a voting threshold of two TRPs is effective, while using the three strongest TRPs provides a useful velocity-accuracy trade-off.
- In the evaluated setting, the assisted results are reported as meeting the cited 3GPP targets for horizontal and vertical position error, velocity error, missed-detection probability, and false-alarm probability.
- Adding more TRPs does not necessarily provide proportional gains because signal-to-noise ratio and geometry affect the quality of the fused estimate.

## Practical implications / use cases

The concept could support network-based UAV awareness, airspace monitoring, and safety or security functions in areas covered by 5G-Advanced ISAC infrastructure. Reusing multiple cellular TRPs for sensing may improve coverage and robustness without requiring a separate sensing-only network.

## Limitations / open questions

- The results are based on the paper's modeled 3GPP NR system-level scenario and assumptions; performance in deployments with different layouts, clutter, mobility, or synchronization conditions remains to be established.
- The paper's evaluation does not by itself demonstrate real-world flight trials or deployment-scale implementation.
- Further work is needed to understand scalability, computational and signaling costs, and the applicability of the approach to future 6G systems.

This summary is based on the PDF metadata and the text and results visible in the repository copy; it is not a substitute for the full paper.
