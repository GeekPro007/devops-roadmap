# 03 - NGINX Reverse Proxy
 
## Problem
Applications run on different ports. Users need one secure entry point.
 
## What I built
NGINX on Ubuntu forwards /app1/ to App 1 (port 5001) and /app2/ to
App 2 (port 5002), and shares /shop/ between two copies of an app
(ports 5011 and 5012). Visitors use HTTPS on port 443 with a
self-signed certificate; port 80 redirects to HTTPS. The apps listen
only on 127.0.0.1 and speak plain HTTP, so TLS ends at NGINX.
 
## Tools
NGINX, OpenSSL, Ubuntu (Xubuntu), Python 3, curl, Git, GitHub
 
## Architecture
[Architecture](architecture.png)

 
## How to run
1. Start the apps in four terminals:
   python3 app.py "App 1" 5001
   python3 app.py "App 2" 5002
   python3 app.py "Shop A" 5011
   python3 app.py "Shop B" 5012
2. Create a certificate (the key stays OUT of Git):
   sudo mkdir -p /etc/nginx/certs
   sudo openssl req -x509 -nodes -newkey rsa:2048 -days 30 \
     -keyout /etc/nginx/certs/localhost.key \
     -out /etc/nginx/certs/localhost.crt -subj "/CN=localhost" \
     -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
3. Install the config:
   sudo cp reverse-proxy.conf /etc/nginx/sites-available/reverse-proxy
   sudo ln -s /etc/nginx/sites-available/reverse-proxy /etc/nginx/sites-enabled/
   sudo rm /etc/nginx/sites-enabled/default
   sudo nginx -t && sudo systemctl reload nginx
4. Test: curl -k https://localhost/app1/ and curl -k https://localhost/shop/
 
## What I learned
-Load balancing requests across two backend applications.
-How reverse proxies forward client requests.
-How TLS encrypts communication between users and the load balancer (HTTPS).
-TLS termination and how backend communication remains unencrypted when using HTTP.
Key Takeaway: HTTPS between users and the load balancer does not automatically encrypt communication between the load balancer and backend applications.
