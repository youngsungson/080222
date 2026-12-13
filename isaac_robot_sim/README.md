# Isaac Sim Robot Simulator

Isaac Sim 5.x용 **스탠드얼론 로봇 시뮬레이터** 스타터입니다.  
Franka Panda 매니퓰레이터와 NVIDIA Jetbot을 씬에 올리고, 관절 위치/속도 데모 루프를 돌립니다.

> 이 Cloud Agent 환경에는 GPU/Isaac Sim이 없습니다.  
> **NVIDIA GPU가 있는 워크스테이션(또는 Isaac Sim 컨테이너)** 에서 실행하세요.

## 사전 요구사항

1. [Isaac Sim 4.5+](https://docs.isaacsim.omniverse.nvidia.com/) 설치 (권장: 5.x)
2. Nucleus / Isaac 에셋 경로 연결 (로봇·환경 USD 로드용)
3. Isaac Sim 루트의 `./python.sh` (Windows: `python.bat`)

## 빠른 실행

Isaac Sim 설치 루트에서:

```bash
# Linux
./python.sh /path/to/080222/isaac_robot_sim/run_simulator.py

# 헤드리스
./python.sh /path/to/080222/isaac_robot_sim/run_simulator.py --headless

# Franka + Jetbot
./python.sh /path/to/080222/isaac_robot_sim/run_simulator.py --robot both

# 설정 파일 지정
./python.sh /path/to/080222/isaac_robot_sim/run_simulator.py \
  --config /path/to/080222/isaac_robot_sim/config/default.yaml
```

## 프로젝트 구조

```text
isaac_robot_sim/
├── run_simulator.py          # 엔트리 (SimulationApp을 가장 먼저 기동)
├── config/default.yaml       # 씬·로봇·제어 기본값
├── sim/
│   ├── config.py             # YAML 로더
│   ├── scene.py              # World / 환경 / 카메라
│   ├── robots/               # Franka, Jetbot 스폰
│   └── controllers/          # 관절 데모 컨트롤러
└── assets/                   # 커스텀 USD/URDF 배치용
```

## 설정 (`config/default.yaml`)

| 키 | 설명 |
|---|---|
| `simulation.headless` | GUI 없이 실행 |
| `scene.environment` | `ground_plane` \| `warehouse` \| `empty` |
| `robot.type` | `franka` \| `jetbot` \| `both` |
| `control.mode` | `joint_demo` \| `hold_home` \| `velocity_demo` |
| `control.demo_cycles` | 바깥쪽 데모 사이클 수 |
| `control.steps_per_cycle` | 사이클당 `world.step` 횟수 |

## 다음에 확장하기

1. **커스텀 로봇**: URDF → USD 변환 후 `assets/`에 두고 `robot.*.usd` 경로 변경  
2. **센서**: 카메라/LiDAR/IMU 프라이머리 추가 후 관측 버퍼를 컨트롤러로 전달  
3. **ROS 2**: Isaac ROS / ROS 2 bridge로 `/joint_states`, `/cmd_vel` 연결  
4. **강화학습**: [Isaac Lab](https://isaac-sim.github.io/IsaacLab/) `ManagerBasedRLEnv`로 이전  
5. **작업 시나리오**: pick-and-place, 네비게이션 스택, 디지털 트윈 플랜트 씬

## 로컬 검증 (Isaac Sim 없이)

설정 로더만 확인:

```bash
cd isaac_robot_sim
pip install -r requirements.txt
python3 scripts/check_config.py
```

## 참고 문서

- [Basic Robot Tutorial](https://docs.isaacsim.omniverse.nvidia.com/5.1.0/introduction/quickstart_isaacsim_robot.html)
- [Hello Robot](https://docs.isaacsim.omniverse.nvidia.com/latest/core_api_tutorials/tutorial_core_hello_robot.html)
- [Scene Setup](https://docs.isaacsim.omniverse.nvidia.com/latest/python_scripting/environment_setup.html)
