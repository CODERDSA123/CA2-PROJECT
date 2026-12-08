# Automated Web Server Deployment Using Ansible

College project by **Arnav Khandelwal**. This project deploys a responsive DevOps automation dashboard to an **existing Ubuntu EC2 managed node** using Ansible from an **existing control node**. It does not create AWS instances or change AWS security groups.

## Project layout

```text
ansible-web-server/
├── ansible.cfg
├── inventory.ini
├── deploy.yml
└── roles/
    └── webserver/
        ├── defaults/main.yml
        ├── tasks/main.yml
        ├── handlers/main.yml
        └── templates/
            ├── index.html.j2
            └── nginx.conf.j2
```

## Values to update before deployment

Edit `inventory.ini` on the **control node**:

```ini
[webservers]
managed_web ansible_host=REPLACE_WITH_MANAGED_NODE_PRIVATE_IP ansible_user=ubuntu ansible_ssh_private_key_file=/home/ubuntu/.ssh/REPLACE_WITH_KEY.pem
```

Replace:

1. `REPLACE_WITH_MANAGED_NODE_PRIVATE_IP` with the managed EC2 instance's **private IPv4 address**.
2. `/home/ubuntu/.ssh/REPLACE_WITH_KEY.pem` with the actual absolute path to the existing PEM private key **on the control node**. Set restrictive permissions on that file (for example, `chmod 400 /home/ubuntu/.ssh/your-key.pem`). Never copy the key into this project or commit it.
3. `ubuntu` only if the managed Ubuntu image uses a different SSH login username.

The website title, web root, and Nginx port are Ansible role defaults in `roles/webserver/defaults/main.yml`. They can be changed there if required; the defaults are a descriptive project title, `/var/www/ansible-web-server`, and HTTP port `80`.

The control node must be able to reach the managed node's private IP. Configure the **existing AWS security group rules** so SSH (TCP 22) is permitted from the control node/private network, not from the public internet. To open the website from a browser, the managed node must have an appropriate inbound HTTP (TCP 80) rule. Restrict its source as appropriate for your demonstration; do not open SSH publicly. This project does not modify security groups.

## Get the files onto the control node

If this VS Code folder is on Windows and the control node already has `~/ansible-web-server`, use Windows PowerShell to copy the project. Set `$Key` to the Windows path of the PEM key used to connect to the **control node**, and replace the control node public IP. Run this from the project parent folder:

```powershell
$Key = "$HOME\Downloads\YOUR-CONTROL-NODE-KEY.pem"
scp -i $Key -r ".\ansible-web-server\ansible.cfg" ".\ansible-web-server\inventory.ini" ".\ansible-web-server\deploy.yml" ".\ansible-web-server\README.md" ".\ansible-web-server\roles" ubuntu@CONTROL_NODE_PUBLIC_IP:~/ansible-web-server/
```

The key for this Windows-to-control-node connection may be different from the managed-node key configured in `inventory.ini`. This command copies project files only; it does not copy either key. If you already opened this project on the control node in VS Code, skip the copy step.

Connect to the control node from Windows PowerShell, if needed:

```powershell
ssh -i "$HOME\Downloads\YOUR-CONTROL-NODE-KEY.pem" ubuntu@CONTROL_NODE_PUBLIC_IP
```

Replace the example key path and control node public IP with your actual values. Keep the key file private.

## Deploy from the control node

On the control node, configure `inventory.ini` as described above, then run:

```bash
cd ~/ansible-web-server
ansible --version
ansible-inventory --list
ansible webservers -m ansible.builtin.ping
ansible-playbook deploy.yml
```

The managed node needs outbound package-repository access for the first Nginx installation. The playbook installs Nginx, creates the website directory, deploys the HTML and Nginx configuration, enables the site, validates the configuration, enables and starts the service, and restarts Nginx through a handler when configuration changes. It then requests the site locally and displays HTTP status **200** only when the health check succeeds. Tasks are designed to be idempotent.

Run the playbook again with `ansible-playbook deploy.yml` to apply changes. A successful play recap and the health-check message confirm the run; the web page itself does not claim a deployment has happened.

## Open the website

After a successful deployment, open this URL in a browser:

```text
http://MANAGED_NODE_PUBLIC_IP/
```

Replace `MANAGED_NODE_PUBLIC_IP` with the managed EC2 instance's actual public IPv4 address (or configured public DNS name). The managed node must have a public route/address and an existing security-group rule allowing HTTP TCP 80 from your client. The private IP in `inventory.ini` is for Ansible's internal SSH connection; it is not the browser URL when connecting over the internet.

## Troubleshooting

### SSH connection or unreachable host

- Confirm the control node and managed node are running and the inventory contains the managed node's current **private** IP.
- Confirm the control node can route to that private IP (for example, both instances are in a connected VPC/network).
- Check the SSH username for the Ubuntu image and the PEM path on the control node.
- On the control node, check key permissions with `chmod 400 /path/to/key.pem`.
- Ensure the existing security group/network rules permit TCP 22 from the control node or its security group. Do not expose port 22 to the public internet.
- Test with `ansible webservers -m ansible.builtin.ping -vvv`. If host-key verification reports an unknown host, verify the instance identity before accepting its SSH host key; host-key checking is enabled.

### Nginx or playbook failure

- Read the failed task and error in the Ansible output, then retry with `ansible-playbook deploy.yml -vvv`.
- Check the remote service and configuration with `sudo systemctl status nginx` and `sudo nginx -t`.
- Review `/var/log/nginx/ansible-web-server.error.log` and `/var/log/nginx/error.log` on the managed node.
- If package installation fails, verify that the managed node has outbound access to its Ubuntu package repositories.

### HTTP health check or browser error

- The playbook health check runs on the managed node against `127.0.0.1` and the configured Nginx port. If it fails, check Nginx status, `sudo nginx -t`, the website files under `/var/www/ansible-web-server`, and the configured port.
- If the local check passes but the browser cannot connect, use the managed node's **public** IP/DNS and verify that the instance has public network routing and the existing security group allows inbound TCP 80 from your client.
- Confirm the URL uses `http://` and the same port configured by `nginx_port` (port 80 needs no explicit port suffix).
