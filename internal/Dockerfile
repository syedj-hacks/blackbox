# Internal jump host: reachable only from the corp network AFTER you get a web foothold.
# Path: web RCE -> discover 172.30.0.30 -> SSH in as jdoe (cracked/reused creds)
#       -> sudo misconfig -> root -> crown jewels.
FROM ubuntu:22.04
RUN apt-get update && apt-get install -y --no-install-recommends \
      openssh-server sudo iproute2 iputils-ping curl python3 && \
    rm -rf /var/lib/apt/lists/*
RUN mkdir -p /run/sshd

# jdoe reuses the password from the web DB (Winter2024!) -> credential-reuse lateral move.
RUN useradd -m -s /bin/bash jdoe && echo 'jdoe:Winter2024!' | chpasswd
RUN echo 'FLAG-13: BLACKBOX{cr3dential_reuse_moves_you_sideways}' > /home/jdoe/user.txt \
 && chown jdoe:jdoe /home/jdoe/user.txt && chmod 640 /home/jdoe/user.txt

# Privesc: jdoe can run find as root with no password (GTFOBins -> root shell).
#   sudo find . -exec /bin/sh \; -quit
RUN echo 'jdoe ALL=(root) NOPASSWD: /usr/bin/find' > /etc/sudoers.d/jdoe

# Root-only loot:
RUN echo 'FLAG-14: BLACKBOX{sud0_find_gtfobins_to_root}' > /root/root.txt \
 && mkdir -p /root/crown_jewels \
 && printf 'customer,ssn,card\nJ.Okoro,412-55-9981,4111111111111111\n' > /root/crown_jewels/customers.csv \
 && echo 'FLAG-15: BLACKBOX{cr0wn_jewels_exfiltrated_game_over}' > /root/crown_jewels/FINAL_FLAG.txt \
 && chmod 700 /root/crown_jewels

RUN sed -i 's/#\?PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config \
 && sed -i 's/#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config
EXPOSE 22
CMD ["/usr/sbin/sshd","-D","-e"]
