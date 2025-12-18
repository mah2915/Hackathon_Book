"""
Chapter Seeding Script
Populate the database with initial chapter content.
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from sqlalchemy import select
from src.config.database import async_session_maker, engine, Base
from src.models.chapter import Chapter


# Chapter content for seeding
CHAPTERS = [
    {
        "order": 1,
        "title": "Foundations of Physical AI",
        "slug": "foundations-of-physical-ai",
        "summary": "Introduction to Physical AI - the intersection of artificial intelligence and the physical world. Covers embodied intelligence, sensorimotor integration, and real-time decision making.",
        "estimated_read_time": 15,
        "content_beginner": """
# Chapter 1: Foundations of Physical AI

Physical AI represents the intersection of artificial intelligence and the physical world.

## What is Physical AI?

Physical AI refers to AI systems that interact directly with the physical environment. Think of robots that can see, move, and manipulate objects in the real world.

**Key Points:**
- Physical AI systems have sensors (like cameras and touch sensors)
- They have actuators (like motors and grippers) to take actions
- They must work in real-time with uncertain information

## Why is Physical AI Different?

Unlike AI that works purely with data, Physical AI must:
1. Deal with the messy real world
2. Make quick decisions
3. Handle unexpected situations safely

## Examples Around Us

- **Robot vacuums** - Navigate homes automatically
- **Self-driving cars** - Perceive roads and traffic
- **Surgical robots** - Assist doctors with precision

## Summary

Physical AI bridges the gap between digital computation and physical action. It's the technology that allows machines to see, think, and act in our world.
""",
        "content_intermediate": """
# Chapter 1: Foundations of Physical AI

Physical AI represents the intersection of artificial intelligence and the physical world. This chapter introduces the core concepts that enable machines to perceive, reason, and act in real environments.

## What is Physical AI?

Physical AI refers to AI systems that interact directly with the physical environment through sensors and actuators. Key capabilities include:

1. **Perception** - Sensing the environment through cameras, LIDAR, touch sensors
2. **Reasoning** - Processing sensor data and making decisions
3. **Action** - Executing movements through motors and actuators

### The Embodiment Hypothesis

Intelligence emerges from the interaction between:
- Computational processing (the "brain")
- Physical structure (the "body")
- Environmental context

This means a robot's physical design fundamentally shapes what it can learn and do.

## Key Concepts

### Sensorimotor Integration

The tight coupling between sensing and acting:
- **Sensor fusion** - Combining multiple sensor inputs
- **State estimation** - Inferring current state from noisy observations
- **Closed-loop control** - Using feedback to guide actions

### Real-time Constraints

Physical AI must operate under strict timing requirements:
- Latency matters for safety
- Decisions must be made with incomplete information
- Balance between reactive responses and deliberate planning

## Physical AI vs Traditional AI

| Aspect | Traditional AI | Physical AI |
|--------|---------------|-------------|
| Environment | Digital, simulated | Physical, real-world |
| Time | Often offline | Real-time critical |
| Uncertainty | Controlled | High, unpredictable |

## Summary

Physical AI bridges digital computation and physical action. Success requires understanding embodiment, real-time constraints, and the challenges of operating in the real world.
""",
        "content_expert": """
# Chapter 1: Foundations of Physical AI

Physical AI represents the convergence of artificial intelligence, robotics, and control theory to create systems that perceive, reason, and act in physical environments.

## Theoretical Foundations

### The Embodiment Thesis

The embodiment thesis posits that intelligence is fundamentally shaped by the physical substrate in which it is realized. Key implications:

1. **Morphological computation** - Body structure performs implicit computation
2. **Sensorimotor contingencies** - Action shapes perception
3. **Ecological rationality** - Cognition adapted to environmental niches

### Situated Cognition Framework

Intelligence arises from continuous interaction with the environment:
- Perception and action are inseparable
- Representations are action-oriented
- The environment serves as external memory

## Core Technical Challenges

### The Perception-Action Loop

The fundamental control loop in Physical AI:

```
Sense → Estimate State → Plan → Act → (repeat)
```

Each stage introduces latency and uncertainty:
- **Sensing**: Noisy, partial observations
- **State estimation**: Filtering and prediction
- **Planning**: Optimizing under constraints
- **Actuation**: Imperfect execution

### Real-time Guarantees

Physical AI systems require predictable timing:
- Hard real-time: Missing deadline causes failure (e.g., balance control)
- Soft real-time: Degraded but acceptable performance
- Strategies: Priority scheduling, anytime algorithms, reactive layers

### Uncertainty Management

Sources of uncertainty in Physical AI:
- **Aleatoric**: Inherent randomness (sensor noise, environment dynamics)
- **Epistemic**: Lack of knowledge (unmodeled phenomena)
- **Approaches**: Probabilistic methods, robust control, safety margins

## Formal Frameworks

### Partially Observable Markov Decision Processes (POMDPs)

Physical AI often operates with incomplete state information:
- State space S, action space A, observation space O
- Transition dynamics T(s'|s,a)
- Observation model O(o|s,a)
- Belief state maintenance and planning

### Control-Theoretic Perspective

Classical control provides analytical tools:
- Stability analysis (Lyapunov methods)
- Performance specifications (rise time, overshoot)
- Robustness to model uncertainty (H∞ control)

## Summary

Physical AI requires integrating insights from AI, robotics, control theory, and cognitive science. Success depends on understanding embodiment, managing uncertainty, and meeting real-time constraints in complex environments.
""",
    },
    {
        "order": 2,
        "title": "Humanoid Robot Anatomy",
        "slug": "humanoid-robot-anatomy",
        "summary": "Understanding the mechanical structure and components of humanoid robots including actuators, sensors, and power systems.",
        "estimated_read_time": 18,
        "content_beginner": """
# Chapter 2: Humanoid Robot Anatomy

Humanoid robots are designed to look and move like humans. Let's explore what makes them work!

## The Robot Body

Just like humans have a skeleton, robots have a **structural frame**:
- **Torso**: The main body that holds everything together
- **Arms**: For reaching and grabbing things
- **Legs**: For walking and balancing
- **Head**: Usually contains cameras for "seeing"

## How Robots Move: Actuators

**Actuators** are like robot muscles - they create movement:

- **Electric motors**: Most common, precise and clean
- **Hydraulic systems**: Very strong, used for heavy lifting
- **Springs**: Help store energy and absorb shocks

## How Robots Sense: Sensors

Robots need to know what's happening around them:

- **Cameras**: Like robot eyes
- **Force sensors**: Feel how hard they're pushing
- **Encoders**: Know exactly where each joint is positioned
- **Gyroscopes**: Sense balance and orientation

## Power

Robots need energy to work:
- Most use **batteries** (like a very big phone battery)
- Typically run for 1-2 hours of active use
- Walking uses a lot of power!

## Summary

Humanoid robots combine mechanical parts, motors, sensors, and batteries to create machines that can move like us.
""",
        "content_intermediate": """
# Chapter 2: Humanoid Robot Anatomy

Humanoid robots combine mechanical engineering, electrical systems, and computing to mimic human form and function.

## Structural Design

### Degrees of Freedom (DoF)

A typical humanoid has 30-50 degrees of freedom:
- Head/Neck: 2-3 DoF
- Each Arm: 6-7 DoF
- Torso: 2-3 DoF
- Each Leg: 6 DoF
- Each Hand: 12-20 DoF

### Materials

Modern humanoids use:
- **Aluminum alloys**: Lightweight structural components
- **Carbon fiber**: High strength-to-weight ratio
- **Titanium**: High-stress joints
- **Soft materials**: Compliant covers for safety

## Actuator Systems

### Electric Motors

Most common in humanoids:
- DC brushless motors
- High efficiency and precise control
- Used with gear reduction for torque

### Series Elastic Actuators (SEA)

Include a spring between motor and load:
- Enable force sensing
- Absorb shocks
- Safer for human interaction
- Store and release energy

### Hydraulic Systems

Used when high force is needed:
- Very high power density
- Used in Boston Dynamics Atlas
- Requires pumps and fluid management

## Sensor Systems

### Proprioceptive (Internal State)
- Joint encoders for position
- IMUs for orientation
- Current sensors for motor load

### Exteroceptive (External World)
- RGB and depth cameras
- LIDAR for 3D scanning
- Tactile sensors for touch

## Power and Computing

### Batteries
- Li-ion most common
- 200-500W for walking
- 1-2 hours typical runtime

### Computing Architecture
- Main CPU for planning
- GPU for perception
- Real-time controllers for motors

## Summary

Humanoid robots integrate mechanical structure, actuators, sensors, power, and computing into a coordinated system that can move and interact like humans.
""",
        "content_expert": """
# Chapter 2: Humanoid Robot Anatomy

This chapter provides a detailed analysis of humanoid robot hardware systems, including actuator dynamics, sensor integration, and power management.

## Mechanical Design Principles

### Kinematics and Workspace Analysis

Humanoid kinematic chains must balance:
- **Dexterity**: Ability to achieve arbitrary end-effector poses
- **Manipulability**: Condition number of the Jacobian
- **Joint limits**: Range of motion constraints

### Structural Dynamics

Mass distribution affects control:
- **Center of mass location**: Critical for balance
- **Moments of inertia**: Affect acceleration capability
- **Natural frequencies**: Avoid resonance during motion

## Actuator Technologies

### Electric Motor Analysis

Torque-speed characteristics:
- τ = Kt * i - τfriction - J * α
- Thermal limits constrain continuous operation
- Gear ratios trade speed for torque

### Series Elastic Actuators (SEA)

Second-order dynamics:
- Motor position to output torque transfer function
- Bandwidth limited by spring stiffness
- Enables impedance control and force estimation

### Quasi-Direct Drive

Minimal gear reduction (< 10:1):
- High backdrivability
- Transparent force control
- Limited torque but excellent dynamics

### Hydraulic Actuator Dynamics

- Valve-controlled systems
- Compressibility effects
- Nonlinear flow characteristics
- High bandwidth achievable

## Advanced Sensing

### Proprioceptive State Estimation

Sensor fusion approaches:
- Extended Kalman Filter for IMU/encoder fusion
- Factor graphs for smoothing
- Contact state estimation

### Tactile Sensing Technologies

| Type | Bandwidth | Resolution | Density |
|------|-----------|------------|---------|
| Resistive | 100 Hz | Low | High |
| Capacitive | 1 kHz | Medium | Medium |
| Optical (GelSight) | 30 Hz | Very High | Medium |
| Barometric | 100 Hz | Medium | High |

### Multi-Modal Fusion

Combining vision, proprioception, and touch:
- Spatiotemporal alignment
- Uncertainty propagation
- Late vs early fusion tradeoffs

## Power Systems

### Battery Technology Comparison

| Chemistry | Energy (Wh/kg) | Power (W/kg) | Cycles |
|-----------|---------------|--------------|--------|
| Li-ion | 150-250 | 250-340 | 500-1000 |
| LiPo | 180-250 | 1000+ | 200-500 |
| LiFePO4 | 90-120 | 200-300 | 2000+ |

### Power Distribution

- DC bus architecture
- Regenerative braking
- Thermal management challenges

## Summary

Modern humanoid robots represent sophisticated integration of mechanical design, actuator technology, sensor systems, and power management. Advances in each area enable more capable and versatile robots.
""",
    },
    {
        "order": 3,
        "title": "Perception and Sensing",
        "slug": "perception-and-sensing",
        "summary": "How robots perceive and understand their environment through sensors, computer vision, and state estimation techniques.",
        "estimated_read_time": 20,
        "content_beginner": """
# Chapter 3: Perception and Sensing

How do robots "see" and understand the world? Let's find out!

## Robot Eyes: Cameras

Robots use cameras to see:
- **Regular cameras**: Like your phone camera, captures color images
- **Depth cameras**: Can measure how far away things are
- **Multiple cameras**: Give robots depth perception, like human eyes

## Finding Objects

Robots need to recognize what they see:
- "That's a cup"
- "There's a person"
- "The door is open"

Modern robots use **AI** to learn what objects look like from thousands of examples.

## Measuring Distance

Robots need to know how far away things are:
- **LIDAR**: Shoots laser beams and measures how long they take to bounce back
- **Depth cameras**: Project patterns and see how they bend
- **Sonar**: Uses sound waves (like dolphins!)

## Knowing Where You Are

Robots need to know their own position:
- **GPS**: Works outdoors (like in your phone)
- **Counting steps**: Track movements from start position
- **Recognizing places**: "I've seen this corner before!"

## Combining Information

Robots combine information from many sensors:
- Camera says "I see a wall"
- LIDAR says "Wall is 2 meters away"
- Together: "There's a wall 2 meters ahead"

This is called **sensor fusion**.

## Summary

Robots perceive the world through cameras, depth sensors, and LIDAR. They use AI to recognize objects and combine multiple sensors for reliable perception.
""",
        "content_intermediate": """
# Chapter 3: Perception and Sensing

Perception transforms raw sensor data into actionable information for robot decision-making.

## Vision Systems

### Camera Types

**RGB Cameras**
- Standard color imaging
- Affected by lighting conditions
- High resolution available

**Depth Cameras**
- Structured light (Intel RealSense)
- Time-of-flight (Azure Kinect)
- Stereo vision

### Computer Vision Tasks

**Object Detection**
- Locate objects with bounding boxes
- Methods: YOLO, Faster R-CNN, DETR
- Real-time performance critical

**Semantic Segmentation**
- Pixel-level classification
- Understand scene structure
- Methods: DeepLab, Mask R-CNN

**Pose Estimation**
- 6-DoF object poses for manipulation
- Human pose for interaction
- Methods: PnP, learning-based

## Depth Sensing

### LIDAR

Light Detection and Ranging:
- Active sensing (emits light)
- High accuracy, long range
- Works in darkness
- Point cloud output

### Stereo Vision

Using two cameras:
- Passive sensing
- Dense depth maps
- Requires texture in scene
- Computationally intensive

## Sensor Fusion

### Why Combine Sensors?

- **Redundancy**: Backup if one fails
- **Complementarity**: Different strengths
- **Accuracy**: Reduce uncertainty

### Kalman Filter

Optimal estimator for linear Gaussian systems:
1. Predict next state
2. Incorporate measurement
3. Update uncertainty

Used extensively for tracking and localization.

## State Estimation

### Localization Methods

- **Dead reckoning**: Integrate motion (drifts over time)
- **Landmark-based**: Recognize known features
- **Map-based**: Match observations to map

### SLAM

Simultaneous Localization and Mapping:
- Build map while localizing
- Chicken-and-egg problem
- Solutions: EKF-SLAM, particle filters, graph optimization

## Summary

Robot perception combines vision, depth sensing, and sensor fusion to understand the environment. State estimation enables robots to know where they are and track objects over time.
""",
        "content_expert": """
# Chapter 3: Perception and Sensing

This chapter covers perception systems for Physical AI, including probabilistic foundations, modern deep learning approaches, and real-time considerations.

## Probabilistic Perception

### Bayesian Sensor Interpretation

Perception as inference:
- P(state | observations) ∝ P(observations | state) P(state)
- Likelihood models capture sensor characteristics
- Priors encode expectations

### Uncertainty Representation

- Parametric: Gaussian distributions
- Non-parametric: Particles, histograms
- Neural: Learned embeddings with uncertainty

## Deep Learning for Perception

### Convolutional Neural Networks

Standard vision backbone:
- Feature hierarchy (edges → textures → parts → objects)
- Transfer learning from ImageNet
- Architecture choices: ResNet, EfficientNet, ConvNeXt

### Vision Transformers

Attention-based perception:
- Global context from early layers
- ViT, Swin Transformer, DINOv2
- Strong zero-shot capabilities

### 3D Perception Networks

Processing point clouds:
- PointNet: Permutation invariant
- Point Transformers: Local attention
- Voxel-based: 3D convolutions

## Sensor Fusion Algorithms

### Extended Kalman Filter (EKF)

For nonlinear systems:
- Linearize around current estimate
- Propagate covariance
- Limitations: Unimodal, linearization errors

### Particle Filters

Monte Carlo approach:
- Sample-based representation
- Handles multi-modal distributions
- Resampling to prevent degeneracy

### Factor Graphs

Unified representation:
- Variables: States to estimate
- Factors: Constraints from sensors/motion
- Optimization: Least squares (Gauss-Newton)
- Used in modern SLAM (GTSAM, g2o)

## SLAM Algorithms

### Visual SLAM

Feature-based:
- ORB-SLAM3: Robust, multi-sensor
- Feature extraction, matching, optimization

Direct methods:
- LSD-SLAM: Operate on pixel intensities
- Better in low-texture environments

### LiDAR SLAM

- ICP (Iterative Closest Point) registration
- LOAM: LiDAR Odometry and Mapping
- LeGO-LOAM: Ground-optimized

### Neural SLAM

Learning-based approaches:
- Neural scene representations (NeRF, Gaussian Splatting)
- End-to-end learning of localization
- Hybrid systems combining classical and learned components

## Real-time Considerations

### Latency Budget

Typical breakdown:
- Sensor capture: 10-30ms
- Neural inference: 10-50ms (GPU)
- State estimation: 1-10ms
- Total: < 100ms for responsive control

### Optimization Strategies

- Model quantization (INT8)
- TensorRT/ONNX optimization
- Edge deployment (Jetson, specialized ASICs)

## Summary

Modern robot perception combines probabilistic foundations with deep learning, using sensor fusion and SLAM to build spatial understanding. Real-time constraints require careful system design and optimization.
""",
    },
    {
        "order": 4,
        "title": "Motion Planning and Control",
        "slug": "motion-planning-and-control",
        "summary": "Algorithms and techniques for robot movement planning, trajectory optimization, and feedback control systems.",
        "estimated_read_time": 22,
        "content_beginner": """
# Chapter 4: Motion Planning and Control

How do robots decide where to move and actually get there? Let's explore!

## Planning a Path

Before moving, robots need to figure out how to get from A to B:
- **Goal**: Where do I want to go?
- **Obstacles**: What's in the way?
- **Path**: How do I get there safely?

It's like planning a route on Google Maps!

## Avoiding Obstacles

Robots can't walk through walls! They need to find paths around obstacles:
- Check if the path is clear
- If blocked, find another way
- Keep checking as they move

## Types of Movement

### Walking
Humanoid robots walk by:
1. Shifting weight to one foot
2. Swinging the other foot forward
3. Transferring weight
4. Repeat!

Balance is tricky - like learning to walk on a beam.

### Reaching
When grabbing objects, robots:
1. See where the object is
2. Plan how to move their arm
3. Carefully approach and grasp

## Staying in Control

Robots use **feedback** to stay on track:
1. Check current position
2. Compare to desired position
3. Adjust if there's an error

Like steering a car - you constantly adjust to stay in your lane.

## Summary

Motion planning finds safe paths to goals. Control systems ensure robots follow those paths accurately. Balance and feedback are key to smooth movement.
""",
        "content_intermediate": """
# Chapter 4: Motion Planning and Control

This chapter covers algorithms for planning robot motion and control systems for accurate execution.

## Configuration Space

### Concept

Configuration space (C-space) represents all possible robot states:
- Position and orientation in 3D
- All joint angles
- C-free: Valid configurations (no collisions)
- C-obstacle: Invalid configurations

### Importance

Planning in C-space:
- Transforms complex robot geometry to a point
- Obstacles expanded by robot shape
- Path planning becomes point navigation

## Path Planning

### Graph-Based Methods

**A* Algorithm**
- Finds shortest path in graphs
- Uses heuristic to guide search
- Optimal with admissible heuristic
- Good for grid-based environments

### Sampling-Based Methods

**RRT (Rapidly-exploring Random Trees)**
1. Start from initial configuration
2. Sample random point in C-space
3. Extend tree toward sample
4. Check for collisions
5. Repeat until goal reached

**PRM (Probabilistic Roadmap)**
- Pre-compute roadmap of C-space
- Sample valid configurations
- Connect nearby samples
- Fast queries after construction

## Trajectory Optimization

### From Path to Trajectory

A trajectory adds timing:
- Position at each time step
- Velocity and acceleration
- Respecting dynamics constraints

### Optimization Methods

**Direct Collocation**
- Discretize trajectory into segments
- Optimize all waypoints simultaneously
- Enforce dynamics as constraints

**Differential Dynamic Programming (DDP)**
- Iteratively improve trajectory
- Local quadratic approximation
- Used in MPC implementations

## Control Systems

### PID Control

Classic feedback control:
```
u(t) = Kp*e + Ki*∫e + Kd*de/dt
```
- P: Proportional to error
- I: Integral eliminates steady-state error
- D: Derivative reduces overshoot

### Model Predictive Control (MPC)

Optimize over prediction horizon:
1. Predict future states
2. Optimize control sequence
3. Apply first control
4. Re-plan next timestep

Handles constraints naturally.

## Bipedal Walking

### Zero Moment Point (ZMP)

For stable walking:
- ZMP must stay within support polygon
- Support polygon: Area under feet
- Violation causes falling

### Gait Generation

Walking phases:
1. Single support (one foot)
2. Double support (transition)
3. Swing phase (moving leg)
4. Stance phase (supporting leg)

## Summary

Motion planning finds collision-free paths through configuration space. Trajectory optimization adds dynamics and timing. Control systems ensure accurate execution with feedback.
""",
        "content_expert": """
# Chapter 4: Motion Planning and Control

This chapter provides an in-depth treatment of motion planning algorithms, trajectory optimization, and control theory for Physical AI systems.

## Configuration Space Theory

### Formal Definition

Configuration space Q is the set of all possible configurations:
- For rigid body: Q = SE(3) (position + orientation)
- For n-link robot: Q = T^n (n-torus for revolute joints)
- Dimension = degrees of freedom

### Obstacle Mapping

Configuration space obstacle:
- C_obs = {q ∈ Q : Robot(q) ∩ Obstacles ≠ ∅}
- C_free = Q \\ C_obs
- Complexity: Computing C_obs explicitly is expensive

## Sampling-Based Planning

### RRT Analysis

Probabilistic completeness:
- As samples → ∞, probability of finding path → 1
- No optimality guarantee for basic RRT

**RRT* (Optimal RRT)**
- Rewiring step ensures asymptotic optimality
- Cost-to-come optimization
- Slower but finds better paths

### PRM Analysis

Two phases:
1. **Construction**: Build roadmap (offline)
2. **Query**: Find path through roadmap (online)

Sampling strategies:
- Uniform random
- Gaussian near obstacles
- Bridge test for narrow passages

## Trajectory Optimization

### Formulation

Minimize cost subject to constraints:
```
min_{u(t)} ∫ L(x,u) dt + Φ(x_f)
subject to:
  ẋ = f(x,u)    (dynamics)
  g(x,u) ≤ 0    (inequality constraints)
  h(x,u) = 0    (equality constraints)
```

### Direct Methods

**Direct Collocation**
- Transcribe ODE constraints to algebraic
- Hermite-Simpson or trapezoidal collocation
- Solve with NLP solver (IPOPT, SNOPT)

**Direct Multiple Shooting**
- Integrate dynamics in segments
- Continuity constraints between segments
- Better numerical conditioning

### Indirect Methods

Pontryagin's Maximum Principle:
- Derive necessary conditions
- Two-point boundary value problem
- Sensitive to initial guess

## Control Theory

### Lyapunov Stability

Stability analysis:
- Find V(x) > 0 (Lyapunov function)
- Show V̇(x) < 0 (decreasing)
- Implies asymptotic stability

### Linear Quadratic Regulator (LQR)

Optimal control for linear systems:
```
min ∫ (x'Qx + u'Ru) dt
subject to: ẋ = Ax + Bu
```

Solution: u = -Kx where K solves Riccati equation

### Model Predictive Control (MPC)

Online optimization:
```
min Σ (x_k'Qx_k + u_k'Ru_k) + x_N'Qfx_N
subject to: x_{k+1} = f(x_k, u_k)
            x ∈ X, u ∈ U
```

Implementation considerations:
- Horizon length tradeoff
- Warm-starting from previous solution
- Real-time feasibility

## Bipedal Locomotion

### Linear Inverted Pendulum Model (LIPM)

Simplified dynamics:
- Assume constant CoM height
- Linear dynamics enable closed-form solutions
- Basis for ZMP-based planning

### Hybrid Dynamics

Walking as hybrid system:
- Continuous dynamics (swing)
- Discrete events (contact)
- Guard conditions (foot touchdown)
- Reset maps (impact dynamics)

### Optimization-Based Control

Whole-body control:
1. Task-space objectives (CoM, foot placement)
2. Constraints (friction, torque limits)
3. Quadratic program solved at 1kHz

## Summary

Motion planning and control for Physical AI requires sophisticated algorithms spanning sampling-based planning, trajectory optimization, and feedback control. Bipedal locomotion introduces hybrid dynamics and real-time optimization challenges.
""",
    },
    {
        "order": 5,
        "title": "Human-Robot Interaction",
        "slug": "human-robot-interaction",
        "summary": "Designing robots that effectively and safely work alongside humans through natural interfaces and collaboration.",
        "estimated_read_time": 18,
        "content_beginner": """
# Chapter 5: Human-Robot Interaction

How do robots work with people safely and naturally?

## Talking to Robots

Robots can communicate in many ways:
- **Voice**: "Hey robot, pick up that cup"
- **Gestures**: Pointing at where to go
- **Touch**: Physically guiding the robot's arm

Modern robots are getting better at understanding natural language!

## Safety First

When robots work around people, safety is critical:
- **Slow down** when humans are nearby
- **Stop** if someone gets too close
- **Be soft** - padding and compliant joints reduce injury risk

## Reading People

Smart robots try to understand human behavior:
- Are you looking at them?
- Do you seem confused?
- Are you pointing at something?

This helps robots respond appropriately.

## Trust

For robots to be useful, people need to trust them:
- **Predictable behavior**: Do what's expected
- **Clear communication**: Show what you're about to do
- **Reliable performance**: Don't make mistakes

Trust is built over time through consistent, safe behavior.

## Working Together

Collaborative robots (cobots) work alongside humans:
- Hand tools to workers
- Hold parts steady
- Do repetitive tasks so humans can focus on skilled work

The best teams combine human intelligence with robot precision!

## Summary

Human-robot interaction requires natural communication, safety mechanisms, and trust. Good HRI makes robots useful partners rather than scary machines.
""",
        "content_intermediate": """
# Chapter 5: Human-Robot Interaction

Designing robots that effectively and safely work alongside humans through natural interfaces.

## Interaction Modalities

### Speech and Language

**Speech Recognition**
- Convert audio to text
- Handle noise and accents
- Real-time processing needed

**Natural Language Understanding**
- Parse user intent
- Handle ambiguity
- Context awareness

**Speech Synthesis**
- Natural-sounding output
- Appropriate prosody
- Emotional expression

### Gesture Recognition

Types of gestures:
- **Deictic**: Pointing
- **Iconic**: Representing objects/actions
- **Symbolic**: Thumbs up, wave
- **Beat**: Emphasis during speech

### Haptic Interaction

Physical contact:
- Force feedback
- Vibrotactile signals
- Hand guiding

## Safety Standards

### ISO Standards

- **ISO 10218**: Industrial robot safety
- **ISO/TS 15066**: Collaborative robots

### Safety Strategies

**Speed and Separation Monitoring**
- Track human position
- Slow/stop when close

**Power and Force Limiting**
- Limit maximum force
- Compliant actuators
- Soft covers

**Hand Guiding**
- Human physically guides robot
- Zero-force control mode

## Social Robotics

### Proxemics

Appropriate social distances:
- Intimate: < 0.5m
- Personal: 0.5-1.2m
- Social: 1.2-3.6m
- Public: > 3.6m

Robots should respect these boundaries.

### Gaze and Attention

- Eye contact establishes connection
- Joint attention for shared focus
- Gaze cues communication

### Uncanny Valley

Near-human appearance can be unsettling:
- Abstract designs often work better
- Consistency important
- Cultural differences matter

## Trust Calibration

### Building Trust

Factors:
- **Reliability**: Consistent performance
- **Transparency**: Explain actions
- **Competence**: Demonstrate capability
- **Predictability**: Expected behavior

### Appropriate Trust

Goal: Trust matches actual capability
- Over-trust: Dangerous over-reliance
- Under-trust: Useful capabilities unused

## Summary

Effective HRI combines natural communication modalities, robust safety systems, and appropriate social behavior. Trust calibration ensures productive human-robot collaboration.
""",
        "content_expert": """
# Chapter 5: Human-Robot Interaction

This chapter covers the theoretical foundations and practical considerations for designing effective human-robot interaction systems.

## Theoretical Frameworks

### Joint Action Theory

Human-robot collaboration as joint action:
- Shared goals
- Mutual responsiveness
- Commitment to joint activity
- Action coordination

### Situation Awareness

Endsley's model applied to HRI:
- Level 1: Perception of elements
- Level 2: Comprehension of situation
- Level 3: Projection of future states

Both human and robot need appropriate SA.

## Communication Systems

### Intent Recognition

Probabilistic models:
- P(intent | observations, context)
- Bayesian inference over possible goals
- Inverse reinforcement learning approaches

### Natural Language Understanding

Modern approaches:
- Large language models (LLMs)
- Grounding in perception
- Dialogue management
- Contextual understanding

### Non-Verbal Communication

Robot expression:
- Motion quality (smoothness, timing)
- Legibility vs predictability tradeoff
- Functional gestures

## Safety Analysis

### Risk Assessment Framework

Per ISO 12100:
1. Determine limits of machinery
2. Identify hazards
3. Estimate risk (severity × probability)
4. Evaluate risk against criteria
5. Implement risk reduction measures

### Contact Force Limits

ISO/TS 15066 defines:
- Transient contact: Higher limits
- Quasi-static contact: Lower limits
- Body region specific values
- Pressure and force thresholds

### Formal Verification

Safety guarantees:
- Reachability analysis
- Control barrier functions
- Verified safe control synthesis

## Trust Models

### Computational Trust Models

Factors in human trust:
- Performance (reliability, competence)
- Process (transparency, predictability)
- Purpose (benevolence, integrity)

Dynamic trust:
- Builds through positive interactions
- Quickly damaged by failures
- Recovery requires consistency

### Trust Calibration Strategies

Techniques:
- Appropriate self-disclosure of capabilities
- Uncertainty communication
- Failure acknowledgment and recovery
- Gradual autonomy handoff

## Interface Design

### Shared Autonomy

Blending human and robot control:
```
u_final = α * u_human + (1-α) * u_robot
```
- α based on confidence, context
- Assistive teleoperation
- Intent prediction

### Transparency Mechanisms

Explaining robot behavior:
- Action visualization
- Prediction display
- Reasoning explanation
- Uncertainty indication

### Adaptive Interfaces

Personalizing interaction:
- Learn user preferences
- Adjust to skill level
- Cultural adaptation

## Evaluation Methods

### Metrics

Quantitative:
- Task performance
- Workload (NASA-TLX)
- Trust questionnaires
- Physiological measures

Qualitative:
- Think-aloud protocols
- Interviews
- Video analysis

### User Studies

Experimental design:
- Within vs between subjects
- Ecological validity
- Wizard-of-Oz methods
- Longitudinal studies

## Summary

Human-robot interaction draws on psychology, control theory, and interface design. Effective HRI requires understanding human cognition, implementing robust safety systems, calibrating trust, and evaluating real-world performance.
""",
    },
    {
        "order": 6,
        "title": "Applications and Future Directions",
        "slug": "applications-and-future",
        "summary": "Current applications and emerging trends in humanoid robotics and Physical AI across industries.",
        "estimated_read_time": 15,
        "content_beginner": """
# Chapter 6: Applications and Future Directions

Where are robots being used today, and what's coming next?

## Robots in Healthcare

**Helping Patients**
- Assist elderly with daily tasks
- Remind people to take medication
- Provide companionship

**Assisting Doctors**
- Surgical robots for precision operations
- Rehabilitation therapy
- Disinfection during pandemics

## Robots in Factories

Robots have worked in factories for decades:
- **Assembly lines**: Building cars and electronics
- **Heavy lifting**: Moving materials
- **Quality control**: Checking for defects

New "cobots" work safely alongside human workers!

## Service Robots

Robots helping in everyday life:
- **Hotels**: Delivering room service
- **Restaurants**: Serving food
- **Stores**: Helping customers find products
- **Homes**: Vacuum cleaners, lawn mowers

## Famous Humanoid Robots

- **Atlas** (Boston Dynamics): Does parkour and backflips!
- **Optimus** (Tesla): Designed for factories
- **Digit** (Agility): Moving boxes in warehouses
- **Pepper**: Friendly customer service robot

## The Future

What's coming:
- Robots in our homes helping with chores
- More capable hands for delicate tasks
- Better AI for understanding what we want
- Lower costs making robots more accessible

## Challenges Remaining

We still need to solve:
- **Cost**: Robots are expensive
- **Reliability**: They break down
- **Dexterity**: Human hands are amazingly capable
- **Intelligence**: Understanding complex situations

## Summary

Humanoid robots are already working in healthcare, manufacturing, and services. The future promises more capable, affordable robots that can truly assist in daily life.
""",
        "content_intermediate": """
# Chapter 6: Applications and Future Directions

Current deployments and emerging trends in Physical AI and humanoid robotics.

## Industry Applications

### Healthcare

**Patient Care**
- Mobility assistance
- Vital sign monitoring
- Medication management
- Social companionship (combating isolation)

**Medical Procedures**
- da Vinci surgical system (700,000+ procedures/year)
- Rehabilitation robotics
- Telepresence for remote consultation

### Manufacturing

**Traditional Automation**
- Welding, painting, assembly
- High volume, fixed tasks
- Cage separation from workers

**Collaborative Robots**
- Work alongside humans
- Flexible deployment
- Easy programming
- Growing market (>$2B annually)

### Logistics

**Warehouse Automation**
- Amazon uses 500,000+ robots
- Pick, pack, and transport
- Autonomous mobile robots (AMRs)

**Last-Mile Delivery**
- Delivery robots (Starship, Nuro)
- Drone delivery trials

## Humanoid Robot Companies

### Boston Dynamics Atlas
- Highly dynamic movement
- Hydraulic actuation
- Research and demonstration platform
- Recently pivoting to electric

### Tesla Optimus
- General-purpose design
- Manufacturing focus initially
- Electric actuation
- Mass production goal

### Agility Robotics Digit
- Purpose-built for logistics
- Amazon pilot deployment
- Production ready
- Electric, backdrivable joints

### Figure
- Commercial humanoid
- AI partnership with OpenAI
- BMW manufacturing pilot

## Emerging Technologies

### Foundation Models for Robotics

**Vision-Language-Action Models**
- RT-2, PaLM-E: Combine perception and action
- Natural language task specification
- Transfer learning from internet data

**Simulation to Real Transfer**
- Train in simulation
- Domain randomization
- Sim-to-real gap narrowing

### Hardware Advances

**Actuators**
- Higher power density motors
- Better backdrivability
- Integrated sensing

**Sensing**
- Soft tactile skins
- Event cameras
- Multi-modal fusion

## Challenges

### Technical

- **Dexterity**: Human-level manipulation
- **Robustness**: Handling edge cases
- **Long-horizon tasks**: Multi-step planning
- **Generalization**: Adapting to new situations

### Deployment

- **Cost**: Still expensive ($50K-500K)
- **Reliability**: MTBF needs improvement
- **Integration**: Fitting into existing workflows
- **Regulation**: Evolving safety standards

## Future Vision

### Near-term (2-5 years)
- Expanded warehouse deployment
- Manufacturing pilots scaling
- Improved dexterity

### Medium-term (5-10 years)
- Home assistance robots
- General-purpose workers
- Widespread service deployment

### Long-term (10+ years)
- Fully autonomous assistants
- Human-level dexterity
- Ubiquitous deployment

## Summary

Physical AI and humanoid robotics are rapidly advancing from research to deployment. While significant challenges remain, the combination of hardware advances and AI capabilities is enabling new applications across industries.
""",
        "content_expert": """
# Chapter 6: Applications and Future Directions

This chapter analyzes the current state and future trajectory of Physical AI and humanoid robotics from technical, commercial, and societal perspectives.

## Commercial Landscape

### Market Analysis

Global robotics market:
- Industrial: ~$50B (2024)
- Service: ~$30B (2024)
- CAGR: 10-15%
- Humanoid segment: Early stage, high growth potential

### Key Players

**Established Companies**
- Boston Dynamics: Technology leader, Hyundai ownership
- ABB, FANUC, KUKA: Industrial incumbents
- iRobot: Consumer robotics

**Emerging Humanoid Companies**
- Tesla: Vertical integration, manufacturing scale
- Figure: Heavy investment, OpenAI partnership
- Agility: First commercial humanoid deployments
- 1X Technologies: OpenAI backed, general purpose
- Sanctuary AI: Dexterity focus

### Business Models

- Robot-as-a-Service (RaaS)
- Capital equipment sales
- Platform + applications
- Data monetization

## Technology Trends

### Foundation Models for Robotics

**Vision-Language-Action (VLA) Models**

Architecture:
- Visual encoder (ViT, ResNet)
- Language model backbone
- Action prediction heads
- End-to-end training

Examples:
- RT-2: PaLM-E + action tokens
- Gato: Multi-task, multi-embodiment
- RoboFlamingo: Few-shot adaptation

Capabilities:
- Zero-shot task generalization
- Natural language instructions
- Reasoning about actions

### Simulation and Synthetic Data

**High-Fidelity Simulation**
- Physics engines: MuJoCo, Isaac Sim
- Rendering: Path tracing, neural rendering
- Domain randomization

**Sim-to-Real Transfer**
- System identification
- Domain adaptation
- Reality gap mitigation

### Hardware Evolution

**Actuator Technology**
- Quasi-direct drive adoption
- Motor-gear integration
- Thermal management advances

**Compute**
- Edge AI chips (NVIDIA Jetson, Hailo)
- Neuromorphic computing emergence
- Energy efficiency focus

## Research Frontiers

### Dexterous Manipulation

Open challenges:
- In-hand manipulation
- Deformable object handling
- Tool use generalization
- Contact-rich assembly

Approaches:
- Tactile-motor learning
- Model-predictive control with contact
- Reinforcement learning with shaped rewards

### Long-Horizon Planning

Challenges:
- Credit assignment over many steps
- Partial observability
- Compositionality

Methods:
- Hierarchical RL
- Language-guided planning
- World models

### Human-Robot Teaming

Research areas:
- Shared mental models
- Adaptive role allocation
- Trust dynamics
- Natural communication

## Deployment Considerations

### Total Cost of Ownership

Components:
- Capital cost: $50K-500K
- Integration: Often 2-5x capital cost
- Maintenance: 10-15% annually
- Training: Significant hidden cost

ROI calculations:
- Labor cost comparison
- Productivity gains
- Quality improvements
- Flexibility value

### Regulatory Landscape

Key frameworks:
- ISO 10218, 13482, TS 15066
- CE marking (Europe)
- OSHA guidelines (US)
- Emerging AI regulations

Liability questions:
- Product liability evolution
- Insurance models
- Certification requirements

## Societal Implications

### Economic Impact

Labor market effects:
- Task displacement vs job displacement
- New job creation (maintenance, programming)
- Skill transition needs
- Productivity gains distribution

### Ethical Considerations

Key issues:
- Autonomous decision-making
- Privacy and surveillance
- Algorithmic bias
- Weapon applications

Governance approaches:
- Industry self-regulation
- Government oversight
- International coordination

## Future Scenarios

### Optimistic Trajectory

2025-2030:
- Humanoids achieve economic viability for specific tasks
- 100K+ units deployed annually
- Dexterity approaches human level for structured tasks

2030-2040:
- General-purpose household robots emerge
- Humanoids common in service industries
- New economic paradigms evolve

### Challenges to Overcome

Technical:
- Reliability for 24/7 operation
- Generalization to unstructured environments
- Long-term autonomy

Social:
- Public acceptance
- Equitable access
- Job transition support

## Summary

Physical AI and humanoid robotics are at an inflection point, driven by advances in AI, hardware, and simulation. While significant technical and societal challenges remain, the trajectory suggests transformative impact across industries. Success requires continued research innovation, thoughtful deployment, and proactive governance.
""",
    },
]


async def seed_chapters(clear_existing: bool = False):
    """
    Seed the database with chapter content.

    Args:
        clear_existing: If True, delete existing chapters first
    """
    async with async_session_maker() as session:
        if clear_existing:
            # Delete existing chapters
            from sqlalchemy import delete
            await session.execute(delete(Chapter))
            await session.commit()
            print("Cleared existing chapters")

        # Check for existing chapters
        result = await session.execute(select(Chapter))
        existing = result.scalars().all()
        existing_slugs = {ch.slug for ch in existing}

        created = 0
        updated = 0

        for chapter_data in CHAPTERS:
            if chapter_data["slug"] in existing_slugs:
                # Update existing chapter
                existing_chapter = next(
                    ch for ch in existing
                    if ch.slug == chapter_data["slug"]
                )
                for key, value in chapter_data.items():
                    setattr(existing_chapter, key, value)
                updated += 1
            else:
                # Create new chapter
                chapter = Chapter(**chapter_data)
                session.add(chapter)
                created += 1

        await session.commit()
        print(f"Seeding complete: {created} created, {updated} updated")


async def main():
    """Main entry point for seeding."""
    import argparse

    parser = argparse.ArgumentParser(description="Seed chapters into database")
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Clear existing chapters before seeding",
    )
    args = parser.parse_args()

    print("=" * 50)
    print("Chapter Seeding Script")
    print("=" * 50)
    print()

    # Create tables if they don't exist
    from src.config.database import engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await seed_chapters(clear_existing=args.clear)

    print()
    print("Done!")


if __name__ == "__main__":
    asyncio.run(main())
