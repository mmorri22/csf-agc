# University of Notre Dame - Computing in Spaceflight
# Apollo Guidance Computer environment (Virtual AGC + DSKY in a web browser)
#
# wxWidgets and Allegro come from Ubuntu packages, so neither has to be
# compiled from source the way it was on the CSE machines.

FROM ubuntu:24.04 AS build
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential python3 unzip pkg-config \
      libwxgtk3.2-dev liballegro4-dev libsdl1.2-dev libncurses-dev libgtk2.0-dev tcl tk \
 && rm -rf /var/lib/apt/lists/*
COPY virtualagc.zip /tmp/virtualagc.zip
RUN mkdir -p /opt && cd /opt && unzip -q /tmp/virtualagc.zip && rm -rf virtualagc/.git /tmp/virtualagc.zip
COPY csf-hooks.py /tmp/csf-hooks.py
RUN python3 /tmp/csf-hooks.py /opt/virtualagc/yaAGC
# Same options as setup_agc.sh.
RUN cd /opt/virtualagc \
 && export CFLAGS="-std=c99" CPPFLAGS="-std=c++11" \
 && make FORCE_cc="/usr/bin/gcc -std=gnu99" FORCE_CC="/usr/bin/g++" clean install > /tmp/build.log 2>&1 \
 || { tail -60 /tmp/build.log; exit 1; }
RUN cd /opt/virtualagc/VirtualAGC \
 && test -x bin/yaYUL && test -x bin/yaAGC && test -x bin/yaDSKY2 && test -x bin/VirtualAGC \
 && find Resources/source \( -name "*.html" -o -name "*.js" -o -name "*.css" \) -delete \
 && mkdir -p /opt/agc && cp -a bin Resources /opt/agc/ \
 && chmod a+rwx /opt/agc/Resources && chmod -R a+rX /opt/agc

FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      libwxgtk3.2-1t64 liballegro4.4t64 libsdl1.2debian libncurses6 tk \
      tigervnc-standalone-server novnc websockify openbox xterm fonts-dejavu-core \
      python3 make nano vim-tiny less procps ca-certificates git \
 && rm -rf /var/lib/apt/lists/* \
 && { ! id ubuntu >/dev/null 2>&1 || userdel -r ubuntu 2>/dev/null; } \
 && useradd -m -u 1000 -s /bin/bash csf
COPY --from=build /opt/agc /opt/agc
COPY course /opt/csf
RUN chmod +x /opt/csf/bin/* && cp -r /usr/share/novnc/. /opt/csf/web/ \
 && printf '\nexport PATH=/opt/csf/bin:/opt/agc/bin:$PATH\nPS1="csf-agc:\\w$ "\n' >> /home/csf/.bashrc
ENV PATH=/opt/csf/bin:/opt/agc/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    DISPLAY=:1 LANG=C.UTF-8 USER=csf HOME=/home/csf
# VS Code attaches as the student, not as root.
LABEL devcontainer.metadata='[{"remoteUser":"csf"}]'
WORKDIR /home/csf/work
EXPOSE 6080
ENTRYPOINT ["/opt/csf/bin/csf-entry"]
CMD ["bash"]
# Links the published image to its GitHub repository. Keep these lines last, so changing them never rebuilds the simulator.
LABEL org.opencontainers.image.source="https://github.com/mmorri22/csf-agc" \
      org.opencontainers.image.description="University of Notre Dame Computing in Spaceflight: Apollo Guidance Computer environment"
