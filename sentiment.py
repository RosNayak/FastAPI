import boto3
import os
from botocore.exceptions import ClientError

s3 = boto3.client('s3', region_name="us-east-2")
ec2 = boto3.client('ec2', region_name="us-east-2")

bucket_name = "udemycoursern21"
ec2_name = "udemycourse"

def create_bucket(name):
    response = s3.list_buckets()
    for bucket in response['Buckets']:
        if bucket['Name'] == name:
            print("Bucket already exists!")
            return
    
    s3.create_bucket(Bucket=bucket_name)
    print("Bucket is created")

def upload_directory(directory_path, s3_prefix):
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            file_path = os.path.join(root, file).replace("\\", "/")
            rel_path = os.path.relpath(file_path, directory_path)
            s3_key = os.path.join(s3_prefix, rel_path).replace("\\", "/")

            s3.upload_file(file_path, bucket_name, s3_key)

# create_bucket(bucket_name)
# upload_directory("model", "model/sentiment_analysis")

def check_ec2_instance(name):
    instance = None
    response = ec2.describe_instances()
    
    for reservation in response["Reservations"]:
        instances = reservation["Instances"][0]
        tags = instances.get("Tags", [])

        for tag in tags:
            if tag.get("Key", "") == "Name" and tag.get("Value", "") == name:
                instance = instances["InstanceId"]

    if instance is None:
        print(f"No instance found with name {name}! Creating....")

    return instance

def create_instance(name):
    instance = check_ec2_instance(name)
    if instance is None:
        response = ec2.run_instances(
            ImageId = "ami-06337c61ad39bac47",
            MinCount = 1,
            MaxCount = 1,
            InstanceType = "t3.micro",
            KeyName = "udemycourse",
            BlockDeviceMappings=[
                {
                    "DeviceName": "/dev/xvda",
                    "Ebs": {
                        "DeleteOnTermination": True,
                        "VolumeSize": 120
                    }
                }
            ]
        )

        instance_id = response["Instances"][0]["InstanceId"]

        ec2.create_tags(Resources=[instance_id], Tags=[
            {
                "Key": "Name",
                "Value": name
            }
        ])

        print(f"Instance with name {name} created.")

def create_security_group(group_name):
    response = ec2.describe_security_groups()
    secutiry_group_id = [x["GroupId"] for x in response["SecurityGroups"] if x["GroupName"] == group_name]
    if secutiry_group_id == []:
        response = ec2.create_security_group(
            GroupName = group_name,
            Description = "Security group for testing"
        )
        secutiry_group_id = response['GroupId']
    else:
        secutiry_group_id = secutiry_group_id[0]
    return secutiry_group_id

def update_security_group(group_id, protocol, port, cidr):
    try:
        response = ec2.authorize_security_group_ingress(
            GroupId = group_id,
            IpPermissions = [
                {
                    "IpProtocol" : protocol,
                    "FromPort" : port,
                    "ToPort" : port,
                    "IpRanges" : [{"CidrIp" : cidr}]
                }
            ]
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "InvalidPermission.Duplicate":
            print("This rule already exists.")
        else:
            print(f"An error occured: {e}")

def wait_for_status(instance_id, target_status):
    while True:
        response = ec2.describe_instances(InstanceIds=instance_id)
        status = response["Reservations"][0]["Instances"][0]["State"]["Name"]
        if status == target_status:
            print(f"Instance {instance_id} is in status {target_status}.")
            break

def start_instance(name):
    instance_id = check_ec2_instance(name)
    if instance_id is not None:
        ec2.start_instances(InstanceId=instance_id)
        wait_for_status(instance_id, "started")

def stop_instance(name):
    instance_id = check_ec2_instance(name)
    if instance_id is not None:
        ec2.stop_instances(InstanceId=instance_id)
        wait_for_status(instance_id, "stopped")

def terminate_instance(name):
    instance_id = check_ec2_instance(name)
    if instance_id is not None:
        ec2.terminate_instances(InstanceId=instance_id)
        wait_for_status(instance_id, "terminated")

# check_ec2_instance(ec2_name)
create_instance(ec2_name)
sec_group_id = create_security_group("udemycoursesecurity")
update_security_group(sec_group_id, "tcp", 80, "0.0.0.0/0")
update_security_group(sec_group_id, "tcp", 22, "0.0.0.0/0")
