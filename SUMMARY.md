**Multi-TRP Assisted UAV Detection in 3GPP 5G-Advanced ISAC Network**  

## High-level summary

This paper investigates multi-TRP (transmission-reception point) assisted unmanned aerial vehicle (UAV) detection in a 3GPP 5G-Advanced integrated sensing and communications (ISAC) network. The study proposes a cooperative sensing framework where multiple TRPs collaborate to enhance detection reliability, localization accuracy, and velocity estimation of UAVs. The research demonstrates that multi-TRP fusion significantly improves performance compared to single-TRP detection and can meet 3GPP sensing performance targets for UAV detection.

## Problem addressed

A single TRP has significant limitations for UAV detection:
- **Limited angular coverage**: A single TRP has restricted field-of-view
- **Blockage and shadowing**: Physical obstructions limit line-of-sight
- **Unfavorable observation geometry**: Angle at which UAV is observed affects measurement quality and accuracy
- **Three-dimensional localization challenges**: Reliable estimates of horizontal position, altitude, and velocity are difficult from a single vantage point
- **Missed detections and false alarms**: Single TRP systems have higher rates of detection errors

## Proposed approach / system concept

### Network Architecture
- **Multi-TRP monostatic sensing framework** based on 3GPP NR specifications
- **Seven-site hexagonal macro-cell layout** with three 120-degree sectors per site, resulting in **21 TRPs total**
- **Co-located transmit and receive uniform rectangular antenna arrays** at each TRP

### Signal Processing
- **CP-OFDM sensing waveform** compatible with 3GPP NR
- **Per-TRP processing pipeline**:
  - Channel estimation
  - Range and Doppler processing
  - Static-clutter suppression
  - CFAR (Constant False Alarm Rate) detection
  - Angle-of-arrival (AoA) estimation

### Detection Fusion Strategy
- **Spatial clustering** to group detections from multiple TRPs
- **Voting threshold mechanism** requiring support from multiple distinct TRPs
- **Position estimation** using SNR-weighted averaging
- **Velocity estimation** from TRPs' radial-velocity measurements

## Main takeaways / contributions

1. **Multi-TRP Cooperation Improves Reliability**: Multi-TRP fusion significantly outperforms single-TRP detection, especially for objects in challenging geometries or shadowed regions

2. **Optimal Voting Threshold**: A voting threshold of **two TRPs** is found to be effective for requiring cooperative detection support

3. **Velocity-Accuracy Trade-off**: Using the **three strongest TRPs** provides a useful balance between velocity estimation accuracy and computational efficiency

4. **3GPP Compliance**: In the evaluated setting, multi-TRP assisted results meet cited 3GPP targets for:
   - Horizontal position error
   - Vertical position error (altitude)
   - Velocity error
   - Missed-detection probability
   - False-alarm probability

5. **Diminishing Gains with More TRPs**: Adding additional TRPs does not necessarily provide proportional performance improvements due to:
   - Signal-to-noise ratio (SNR) limitations
   - Observation geometry constraints
   - Measurement quality degradation with weaker TRPs

## Practical implications / use cases

- **Network-based UAV Awareness**: Leveraging cellular infrastructure for continuous airspace monitoring
- **Airspace Monitoring**: Real-time detection and tracking of UAVs in controlled airspace
- **Safety and Security Functions**: Detecting unauthorized or rogue UAVs in areas covered by 5G-Advanced ISAC infrastructure
- **Spectrum Efficiency**: Reusing multiple cellular TRPs for sensing without dedicated infrastructure
- **Integrated Sensing and Communication**: Simultaneous communication and sensing from the same network infrastructure

## Limitations / open questions

1. **Simulation-Based Evaluation**: Results are based on modeled 3GPP NR system-level scenarios; real-world performance in deployments with different layouts, clutter characteristics, mobility patterns, or synchronization conditions remains to be validated

2. **No Flight Trials**: The paper's evaluation does not include real-world flight trials or deployment-scale implementation demonstrations

3. **Scalability Concerns**: 
   - Computational complexity of multi-TRP fusion
   - Signaling overhead for coordination between TRPs
   - Impact of increasing number of TRPs on performance

4. **Future Directions**:
   - Applicability to 6G systems and beyond
   - Performance under non-ideal synchronization conditions
   - Handling of dynamic TRP configurations
   - Robustness to TRP failures or service degradation

## Key Technical Specifications

- **Standard**: 3GPP NR (New Radio)
- **Waveform**: CP-OFDM (Cyclic Prefix OFDM)
- **Sensing Type**: Monostatic (co-located transmit and receive)
- **Array Type**: Uniform Rectangular Arrays (URA)
- **Target**: Unmanned Aerial Vehicles (UAVs)
- **Network Layout**: Hexagonal macro-cell configuration (21 TRPs)

## Related References

This work contributes to the emerging field of integrated sensing and communications (ISAC) within 3GPP standards, addressing cooperative multi-node sensing architectures for next-generation wireless networks.

---

*This summary is based on the PDF content and text visible in the repository. It is not a substitute for the full paper. For complete technical details, please refer to the full PDF document: "Multi-TRP Assisted UAV Detection with ISAC.pdf"*
