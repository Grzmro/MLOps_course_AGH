import pulumi
import pulumi_aws as aws
import pulumi_command as command

# AWS Academy pozwala tworzyć buckety tylko w tych dwóch regionach,
# w innych s3:CreateBucket kończy się AccessDenied
regions = ["us-east-1", "us-west-2"]
bucket_names = []
bucket_arns = {}

for region in regions:
    provider = aws.Provider(f"provider-{region}", region=region)

    name = f"lab-bucket-grzmro-2026-{region}"
    tags = f"'TagSet=[{{Key=Region,Value={region}}}]'"

    # obejście zamiast aws.s3.Bucket (SCP blokuje GetBucketObjectLockConfiguration)
    bucket = command.local.Command(f"bucket-{region}",
        create=f"aws s3 mb s3://{name} --region {region}"
               f" && aws s3api put-bucket-tagging --bucket {name} --region {region} --tagging {tags}",
        delete=f"aws s3 rb s3://{name} --region {region}"
    )
    bucket_name = bucket.stdout.apply(lambda _, name=name: name)

    aws.s3.BucketVersioning(f"versioning-{region}",
        bucket=bucket_name,
        versioning_configuration=aws.s3.BucketVersioningVersioningConfigurationArgs(
            status="Enabled"
        ),
        opts=pulumi.ResourceOptions(provider=provider)
    )

    aws.s3.BucketLifecycleConfiguration(f"lifecycle-{region}",
        bucket=bucket_name,
        rules=[aws.s3.BucketLifecycleConfigurationRuleArgs(
            id="glacier-transition",
            status="Enabled",
            transitions=[aws.s3.BucketLifecycleConfigurationRuleTransitionArgs(
                days=90,
                storage_class="GLACIER"
            )]
        )],
        opts=pulumi.ResourceOptions(provider=provider)
    )

    bucket_names.append(bucket_name)
    bucket_arns[region] = pulumi.Output.format("arn:aws:s3:::{0}", bucket_name)

pulumi.export("bucket_names", bucket_names)
pulumi.export("bucket_arns", bucket_arns)