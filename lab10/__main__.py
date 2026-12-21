import pulumi
from components import RegionalBucket

regions = ["us-east-1", "us-west-2"]

buckets = [
    RegionalBucket("lab-us-east-1", region="us-east-1",
                   bucket_name_prefix="grzmro-2026", lifecycle_days=30),
    RegionalBucket("lab-us-west-2", region="us-west-2",
                   bucket_name_prefix="grzmro-2026", lifecycle_days=60),
]

pulumi.export("bucket_arns", {r: b.bucket_arn for r, b in zip(regions, buckets)})