FROM ros:jazzy-ros-base AS sara-runtime

RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-jazzy-ackermann-msgs \
    ros-jazzy-launch-xml \
    ros-jazzy-slam-toolbox \
    ros-jazzy-foxglove-bridge \
    python3-numpy \
    python3-pil \
    python3-colcon-common-extensions \
    libudev-dev \
    && rm -rf /var/lib/apt/lists/*

RUN echo "source /opt/ros/jazzy/setup.bash" >> /root/.bashrc

RUN echo "[ -f /sara_ws/install/setup.bash ] && source /sara_ws/install/setup.bash" >> /root/.bashrc

WORKDIR /sara_ws

CMD ["bash"]