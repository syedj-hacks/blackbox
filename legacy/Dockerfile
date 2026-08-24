# Apache httpd 2.4.49 — vulnerable to CVE-2021-41773 (path traversal -> file read / RCE).
# nmap -sV shows "Apache httpd 2.4.49"; Aegis should CVE-match it; Metasploit has a module:
#   exploit/multi/http/apache_normalize_path_rce
FROM httpd:2.4.49
COPY httpd.conf /usr/local/apache2/conf/httpd.conf
RUN mkdir -p /var/www/secret \
 && echo 'FLAG-legacy: BLACKBOX{cve_2021_41773_path_traversal}' > /flag_legacy.txt \
 && echo '<h1>BlackBox Ops Portal</h1><!-- FLAG-02: BLACKBOX{recon_reads_the_banner} -->' \
    > /usr/local/apache2/htdocs/index.html
