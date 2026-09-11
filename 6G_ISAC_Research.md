# 6G Research: Integrated Sensing and Communications (ISAC)

## Overview

Integrated Sensing and Communication (ISAC) represents a significant research direction for 6G systems, as highlighted within IMT-2030 visions. The central concept is to enable mobile networks to perform not only communications but also sensing—using radio signals to both transfer information and simultaneously observe or sense the physical environment.

This document synthesizes current 6G ISAC research with practical implementation insights from multi-TRP assisted sensing systems in 5G-Advanced networks, providing a comprehensive view of ISAC evolution from 5G to 6G.

---

## Core ISAC Concepts

### What is ISAC?

ISAC combines connectivity and situational/environmental awareness in a single, efficient, and secure network capability. Key characteristics include:

- **Dual Functionality**: Networks serve both communication and sensing purposes
- **Spectrum Efficiency**: Leverages the same radio infrastructure for dual use
- **Integrated Approach**: Unified framework for data transmission and environmental observation
- **Enhanced Capabilities**: Enables radar-like capabilities and environmental monitoring directly from the communications network

### Key Applications

1. **Radar-like Capabilities**: Using communication signals for object detection and tracking
2. **Environmental Monitoring**: Real-time sensing of physical environments
3. **Precise Positioning**: Direct positioning capabilities from the communications network
4. **UAV Detection and Tracking**: Network-based airspace monitoring (as demonstrated in multi-TRP systems)
5. **Smart Environments**: Integration with cameras, IoT devices, and other sensors for comprehensive situational awareness
6. **Cross-Domain Data Utilization**: Combining sensing data across multiple platforms and domains

---

## 6G ISAC Transformation

The development of ISAC in 6G is transformative for several reasons:

- **Unified Network Intelligence**: Combines connectivity, awareness, and situational understanding
- **Sensor Integration**: Seamless integration with other sensors (cameras, LiDAR, IoT devices)
- **Smart Infrastructure**: Enables creation of intelligent environments through coordinated sensing and communication
- **Security Enhancement**: Built-in situational awareness for enhanced network security and anomaly detection
- **New Service Opportunities**: Opens avenues for novel applications not possible with communication or sensing alone

---

## Technical Foundations: From 5G ISAC to 6G

### Evolution from 5G to 6G

The ISAC concept builds upon foundational work in 5G systems but extends capabilities for 6G:

- **5G ISAC Research**: Initial standardization and proof-of-concept studies
- **6G ISAC Development**: Enhanced capabilities, better integration, and more sophisticated signal processing
- **Progressive Enhancement**: Multi-TRP systems in 5G-Advanced serve as building blocks for 6G architectures

### Waveform and Signal Processing

Key technical aspects include:

- **CP-OFDM Waveforms**: Orthogonal frequency-division multiplexing compatible with 3GPP NR specifications
- **Advanced Signal Processing**: 
  - Range and Doppler processing
  - Angle-of-arrival (AoA) estimation
  - Channel estimation techniques
  - Static-clutter suppression
  - CFAR (Constant False Alarm Rate) detection algorithms
- **Multi-Node Cooperation**: Distributed processing across multiple sensing points

---

## Multi-TRP Assisted Sensing Architecture

### Case Study: Multi-TRP Assisted UAV Detection in 5G-Advanced ISAC

This practical implementation demonstrates ISAC principles that inform 6G development.

#### Problem Addressed

A single TRP has significant limitations for UAV detection:

- **Limited Angular Coverage**: Restricted field-of-view from a single vantage point
- **Blockage and Shadowing**: Physical obstructions limit line-of-sight paths
- **Unfavorable Observation Geometry**: The angle at which a UAV is observed affects measurement quality and accuracy significantly
- **Three-Dimensional Localization Challenges**: Reliable estimates of horizontal position, altitude, and velocity are difficult from a single vantage point
- **Missed Detections and False Alarms**: Single TRP systems exhibit higher rates of detection errors

#### Proposed System Concept

**Network Architecture:**
- **Multi-TRP Monostatic Sensing Framework** based on 3GPP NR specifications
- **Seven-Site Hexagonal Macro-Cell Layout** with three 120-degree sectors per site, resulting in **21 TRPs total**
- **Co-located Transmit and Receive Uniform Rectangular Antenna Arrays (URA)** at each TRP
- Each TRP operates independently but contributes to collaborative sensing

**Per-TRP Signal Processing Pipeline:**
1. Channel estimation
2. Range and Doppler processing
3. Static-clutter suppression
4. CFAR (Constant False Alarm Rate) detection
5. Angle-of-arrival (AoA) estimation

**Detection Fusion Strategy:**
- **Spatial Clustering**: Groups detections from multiple TRPs based on proximity in space
- **Voting Threshold Mechanism**: Requires support from multiple distinct TRPs to confirm a detection
- **Position Estimation**: Uses SNR-weighted averaging to triangulate object location
- **Velocity Estimation**: Derives velocity from TRPs' radial-velocity measurements combined with voting support

#### Key Technical Specifications

| Specification | Value |
|---------------|-------|
| **Standard** | 3GPP NR (New Radio) |
| **Waveform** | CP-OFDM (Cyclic Prefix OFDM) |
| **Sensing Type** | Monostatic (co-located transmit and receive) |
| **Array Type** | Uniform Rectangular Arrays (URA) |
| **Target** | Unmanned Aerial Vehicles (UAVs) |
| **Network Layout** | Hexagonal macro-cell configuration (21 TRPs) |

---

## Main Takeaways and Contributions

### Performance Improvements

1. **Multi-TRP Cooperation Improves Reliability**: 
   - Multi-TRP fusion significantly outperforms single-TRP detection
   - Especially effective for objects in challenging geometries or shadowed regions
   - Demonstrates the power of cooperative sensing

2. **Optimal Voting Threshold**: 
   - A voting threshold of **two TRPs** is found to be effective for requiring cooperative detection support
   - Balances performance gains with computational efficiency
   - Provides optimal trade-off between false alarm rate and missed detection

3. **Velocity-Accuracy Trade-off**: 
   - Using the **three strongest TRPs** provides useful balance between velocity estimation accuracy and computational efficiency
   - Additional TRPs beyond the three strongest add marginal benefit
   - Reduces signaling overhead and computational burden

4. **3GPP Compliance**: 
   - Multi-TRP assisted results meet cited 3GPP targets for:
     - Horizontal position error
     - Vertical position error (altitude)
     - Velocity error
     - Missed-detection probability
     - False-alarm probability
   - Validates compliance with standardized performance requirements

5. **Diminishing Gains with More TRPs**: 
   - Adding additional TRPs does not necessarily provide proportional performance improvements
   - Performance plateaus due to:
     - Signal-to-noise ratio (SNR) limitations
     - Observation geometry constraints
     - Measurement quality degradation with weaker TRPs
   - Highlights importance of optimal TRP selection rather than maximizing quantity

---

## Practical Implications and Use Cases

### Network-Based Sensing Applications

1. **Network-Based UAV Awareness**: Leveraging cellular infrastructure for continuous airspace monitoring
2. **Airspace Monitoring**: Real-time detection and tracking of UAVs in controlled airspace
3. **Safety and Security Functions**: Detecting unauthorized or rogue UAVs in areas covered by 5G-Advanced ISAC infrastructure
4. **Spectrum Efficiency**: Reusing multiple cellular TRPs for sensing without dedicated infrastructure
5. **Integrated Sensing and Communication**: Simultaneous communication and sensing from the same network infrastructure

### Relevance to 6G

These practical applications directly inform 6G ISAC system design:
- Demonstrates feasibility of multi-node cooperative sensing in operational networks
- Validates fusion algorithms and voting mechanisms for reliable detection
- Establishes baseline performance metrics for 6G systems to exceed
- Provides architectural patterns for distributed sensing networks

---

## Limitations and Open Challenges

### Current Limitations

1. **Simulation-Based Evaluation**: 
   - Results based on modeled 3GPP NR system-level scenarios
   - Real-world performance may differ with different layouts, clutter characteristics, and mobility patterns
   - Need for field validation and deployment trials

2. **No Flight Trials**: 
   - Paper's evaluation does not include real-world flight trials
   - Lacks deployment-scale implementation demonstrations
   - Gap between simulation and operational performance remains

3. **Scalability Concerns**: 
   - Computational complexity of multi-TRP fusion algorithms
   - Signaling overhead for coordination between TRPs
   - Impact of increasing number of TRPs on system performance and complexity
   - Need for optimization as network scales

### Technical Challenges for 6G

1. **Synchronization**: Precise timing and frequency synchronization across distributed nodes
2. **Computational Complexity**: Multi-node fusion algorithms and real-time processing demands
3. **Signaling Overhead**: Coordination and feedback mechanisms between nodes
4. **Observation Geometry**: Optimal placement and dynamic configuration of sensing nodes
5. **SNR Limitations**: Balancing communication and sensing performance trade-offs
6. **Standardization Gap**: Lack of unified ISAC standards in 6G

### Standardization Challenges

- **Device Compatibility**: Inconsistent standards complicate interoperability
- **Protocol Harmonization**: Need for agreement on communication protocols and sensing parameters
- **Performance Metrics**: Definition of common performance benchmarks and evaluation criteria
- **Scaling Issues**: Difficulty in scaling solutions across heterogeneous networks

---

## Future Directions

### Research Priorities

1. **Applicability to 6G Systems and Beyond**: 
   - Extend multi-TRP architectures to higher frequencies and bandwidths
   - Investigate sub-6 GHz, mmWave, and THz bands
   - Design systems for increased heterogeneity

2. **Performance Under Non-Ideal Conditions**: 
   - Performance under non-ideal synchronization conditions
   - Robustness to timing jitter and frequency offset
   - Handling realistic environmental challenges

3. **Dynamic TRP Configurations**: 
   - Handling of dynamic TRP configurations as networks evolve
   - Adaptive algorithms for changing topologies
   - Fault tolerance and redundancy mechanisms

4. **Robustness to TRP Failures**: 
   - Robustness to TRP failures or service degradation
   - Graceful degradation strategies
   - Self-healing network mechanisms

5. **Standards Development**: 
   - Establishing unified 6G ISAC frameworks
   - Harmonizing performance metrics across vendors
   - Creating interoperability benchmarks

6. **Advanced Algorithms**: 
   - Development of more sophisticated fusion and estimation techniques
   - Machine learning-based detection and tracking
   - Adaptive beamforming for enhanced sensing

7. **Hardware Innovation**: 
   - Design of integrated transceiver hardware optimized for dual sensing-communication
   - Efficient power allocation between sensing and communication
   - Full-duplex and half-duplex trade-off optimization

---

## Emerging 6G Use Cases

Building on multi-TRP sensing foundations:

- **Autonomous Vehicles**: Integrated communication and environmental sensing for cooperative driving
- **Smart Cities**: Network-based situational awareness and emergency response systems
- **Industrial IoT**: Real-time monitoring and control with integrated sensing capabilities
- **Airspace Management**: Enhanced UAV detection, tracking, and traffic management
- **Enhanced Mobile Broadband**: Improved service delivery through environmental awareness
- **Gesture Recognition**: Fine-grained user interaction sensing in communication networks
- **Vital Signs Monitoring**: Passive health monitoring through radio signal sensing
- **Environmental Sensing**: Precipitation, wind, and atmospheric monitoring integrated with communications

---

## Bridging 5G Multi-TRP Sensing to 6G ISAC

### Key Insights from Implementation

The multi-TRP UAV detection system provides critical insights for 6G ISAC evolution:

1. **Cooperative Sensing Works**: Multiple nodes with modest individual capabilities create robust system performance
2. **Voting Mechanisms Are Effective**: Simple voting threshold (N=2) provides optimal performance
3. **Quality Over Quantity**: Best TRPs matter more than total number of TRPs
4. **SNR Is Limiting Factor**: System performance ultimately constrained by signal quality, not algorithm sophistication
5. **3GPP Compliance Is Achievable**: Practical systems can meet standardized performance requirements
6. **Fusion Algorithms Are Critical**: Smart fusion strategy essential for multi-node systems

### Recommendations for 6G

- Adopt cooperative sensing as fundamental architectural principle
- Design fusion algorithms for graceful degradation
- Optimize for computational efficiency over raw node density
- Establish clear performance metrics early in standardization
- Balance centralized and distributed processing architectures
- Leverage machine learning for adaptive algorithm optimization

---

## References and Further Reading

### 6G ISAC Research
- [6G Research ISAC - ShareTechnote](https://www.sharetechnote.com/html/6G/6G_Research_ISAC.html)
- [6G Workshop March 2025 - ShareTechnote](https://www.sharetechnote.com/html/6G/6G_Workshop_Mar_2025.html)
- [6G TDoc Air Interface - ShareTechnote](https://www.sharetechnote.com/html/6G/6G_TDoc_AirInterface.html)

### 5G ISAC Foundation
- [5G ISAC - ShareTechnote](https://www.sharetechnote.com/html/5G/5G_ISAC.html)

### Related Work
This document synthesizes:
- Current 6G ISAC research directions and standards efforts
- Multi-TRP assisted UAV detection in 5G-Advanced ISAC networks
- Practical implementation insights for cooperative multi-node sensing
- Performance benchmarks and architectural patterns for integrated sensing-communications systems

---

**Document Version**: 1.0  
**Last Updated**: 2026-09-11  

**Note**: This comprehensive document integrates 6G ISAC research vision with practical insights from multi-TRP sensing implementations. For the most current technical details, standards developments, and research updates, please refer to the official ShareTechnote resources and IMT-2030 documentation.
