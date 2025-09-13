import pulumi
import pulumi_aws as aws

# Security Group que abre puertos 22 (ssh) y 8000 (Flask)
sg = aws.ec2.SecurityGroup(
    "flask-sg",
    description="Allow SSH and Flask on 8000",
    ingress=[
        {"protocol": "tcp", "from_port": 22, "to_port": 22, "cidr_blocks": ["0.0.0.0/0"]},
        {"protocol": "tcp", "from_port": 8000, "to_port": 8000, "cidr_blocks": ["0.0.0.0/0"]},
    ],
    egress=[{"protocol": "-1", "from_port": 0, "to_port": 0, "cidr_blocks": ["0.0.0.0/0"]}],
)

# Buscar la última AMI de Ubuntu 20.04 en tu región
ami = aws.ec2.get_ami(
    most_recent=True,
    owners=["099720109477"],  # Canonical (Ubuntu)
    filters=[{"name": "name", "values": ["ubuntu/images/hvm-ssd/ubuntu-focal-20.04-amd64-server-*"]}],
)

# User data para instalar dependencias, clonar repo y ejecutar Flask
user_data = """#!/bin/bash
apt update -y
apt install -y python3-pip git
cd /home/ubuntu
git clone https://github.com/JosephAnderson234/api-students.git app
cd app
pip3 install flask
python3 app.py
"""

# Instancia EC2
server = aws.ec2.Instance(
    "flask-server",
    instance_type="t2.micro",
    vpc_security_group_ids=[sg.id],
    ami=ami.id,
    user_data=user_data,
    tags={"Name": "Pulumi deploy"},
)

pulumi.export("public_ip", server.public_ip)
pulumi.export("public_dns", server.public_dns)
