# CTB-MusicVisualizer
 Python-based visual emotion dictionary for the hearing-impaired. (CTB Research Project)

Tongjian Music: A Music Perception Platform for the Deaf Based on Multi-modal Interaction

This repository contains the source code for my independent research project submitted to the China Thinks Big (CTB) Global Challenge.

Project Overview

Conventional auditory perception often excludes individuals with hearing loss. This project develops "Tongjian Music," a Python-based visualization software designed to translate auditory emotional content into a visual language. Instead of merely displaying sound waves, it constructs a specific Visual Emotion Dictionary to help deaf users and guitar beginners perceive the emotional contour of music.

Core System Logic

Rule-Based Emotion Mapping: The system extracts two primary features from audio inputs (microphone or preloaded files): loudness and pitch. These features are processed through a deliberate, coarse decision rule table to categorize audio into six emotional labels: happy, peaceful, sad, romantic, dreamy, and intense.
Visual Rendering: Pygame is utilized to dynamically render geometric shapes, colors, and motion trajectories corresponding to the identified emotion (e.g., upward bouncing balls for "happy," slowly expanding ripples for "sad").
Preloaded & Live Modes: Supports hand-authored visual timelines for five classic songs and real-time visualization for live audio recording.

Safety & Accessibility Compliance

High-contrast flicker (3–30 Hz) is a documented trigger for photosensitive seizures. Treating this as a strict design constraint, the prototype limits all visual luminance reversals to ≤ 3 Hz (compliant with WCAG 2.3.1 standards). High-contrast mode is strictly opt-in, with a low-saturation minimalist mode set as the default.

User Testing & Validation

The prototype was tested in two rounds at a local special education school:
Participants: 19 deaf adolescents, 12 general users, and 1 guitar beginner.
Results: In Round 1, 70–80% of participants matched the intended emotion for the five tested pieces. In Round 2, 77.8% (7/9) correctly identified the emotion of "Ode to Joy."
(Note: The testing measured the legibility of the visual dictionary rather than the absolute accuracy of the recording algorithm, as the materials were hand-authored.)

Tech Stack

Language: Python 3.13
Libraries: Pygame (Rendering), NumPy (Feature arithmetic), SoundDevice (Audio input).
