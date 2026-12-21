import pulumi
import pulumi_aws as aws
import pulumi_command as command


class RegionalBucket(pulumi.ComponentResource):
    def __init__(self, name: str, region: str, bucket_name_prefix: str,
                 lifecycle_days: int = 90, opts=None):
        super().__init__("lab:index:RegionalBucket", name, {}, opts)

        child_opts = pulumi.ResourceOptions(parent=self)

        provider = aws.Provider(f"{name}-provider",
            region=region,
            opts=child_opts
        )

        resource_opts = pulumi.ResourceOptions(parent=self, provider=provider)

        bucket_name = f"{bucket_name_prefix}-{name}"
        tags = f"'TagSet=[{{Key=Region,Value={region}}}]'"

        # obejście zamiast aws.s3.Bucket (SCP blokuje GetBucketObjectLockConfiguration)
        bucket = command.local.Command(f"{name}-bucket",
            create=f"aws s3 mb s3://{bucket_name} --region {region}"
                   f" && aws s3api put-bucket-tagging --bucket {bucket_name} --region {region} --tagging {tags}",
            delete=f"aws s3 rb s3://{bucket_name} --region {region}",
            opts=child_opts
        )
        self.bucket_id = bucket.stdout.apply(lambda _: bucket_name)
        self.bucket_arn = pulumi.Output.format("arn:aws:s3:::{0}", self.bucket_id)

        aws.s3.BucketVersioning(f"{name}-versioning",
            bucket=self.bucket_id,
            versioning_configuration=aws.s3.BucketVersioningVersioningConfigurationArgs(
                status="Enabled"
            ),
            opts=resource_opts
        )

        aws.s3.BucketLifecycleConfiguration(f"{name}-lifecycle",
            bucket=self.bucket_id,
            rules=[aws.s3.BucketLifecycleConfigurationRuleArgs(
                id="glacier-transition",
                status="Enabled",
                transitions=[aws.s3.BucketLifecycleConfigurationRuleTransitionArgs(
                    days=lifecycle_days,
                    storage_class="GLACIER"
                )]
            )],
            opts=resource_opts
        )

        self.register_outputs({
            "bucket_id": self.bucket_id,
            "bucket_arn": self.bucket_arn
        })