# ROS 2 perception and monitoring project

A Python learning project exploring how to split camera processing, perception and decision logic across ROS 2 nodes. It was developed around a camera-based proctoring prototype.

## How the nodes connect

`camera_node.py` publishes frames on `/camera_frames`. The face, object and depth nodes process those frames and publish their own results. The behavior node combines these outputs, the rule node produces violation events, and the alert and monitor nodes handle notifications and display.

| File | Responsibility |
| --- | --- |
| `camera_node.py` | Camera input and image publishing |
| `face_node.py` | Face-related image processing |
| `object_node.py` | YOLO object detection |
| `depth_node.py` | Depth estimation using PyTorch |
| `behavior_node.py` | Combines face, object and depth messages |
| `rule_node.py` | Evaluates behavior messages and publishes events |
| `alert_node.py` | Handles alert events |
| `monitor_node.py` | Displays camera frames and system messages |

## Tools and current state

The source uses ROS 2 Python APIs, OpenCV, `cv_bridge`, Ultralytics YOLO, NumPy and PyTorch. `setup.py` defines eight console entry points under the package name `proctoring_system`.

This repository contains the node source and package metadata. The files at the repository root still need arranging into a standard ROS workspace package, and the metadata contains template fields. Treat it as source to inspect and develop further, rather than a ready-to-install package.

The current code is a perception and monitoring prototype; it does not implement a complete visual SLAM system. No detection-accuracy or latency benchmark is published here.

[My other robotics and control projects](https://eslamnawar-portofoilio.vercel.app/)
