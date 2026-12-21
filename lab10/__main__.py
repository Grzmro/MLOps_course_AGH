import pulumi
import pulumi_aws as aws
import pulumi_command as command

BUCKET_NAME = "lab-bucket-grzmro-2026"

# aws.s3.Bucket nie działa w AWS Academy (SCP blokuje GetBucketObjectLockConfiguration),
# dlatego bucket tworzy AWS CLI uruchamiane przez Pulumi
bucket = command.local.Command("lab-bucket",
    create=f"aws s3 mb s3://{BUCKET_NAME} --region us-east-1",
    delete=f"aws s3 rb s3://{BUCKET_NAME} --region us-east-1"
)
bucket_name = bucket.stdout.apply(lambda _: BUCKET_NAME)
bucket_arn = pulumi.Output.format("arn:aws:s3:::{0}", bucket_name)

uploaded_file = aws.s3.BucketObject("hello-file",
    bucket=bucket_name,
    key="hello.txt",
    content="Hello from Pulumi!",
    content_type="text/plain"
)

website = aws.s3.BucketWebsiteConfiguration("website",
    bucket=bucket_name,
    index_document=aws.s3.BucketWebsiteConfigurationIndexDocumentArgs(
        suffix="index.html"
    )
)

pab = aws.s3.BucketPublicAccessBlock("public-access-block",
    bucket=bucket_name,
    block_public_acls=False,
    block_public_policy=False,
    ignore_public_acls=False,
    restrict_public_buckets=False
)

policy_document = pulumi.Output.format('{{"Version":"2012-10-17","Statement":[{{"Effect":"Allow","Principal":"*","Action":"s3:GetObject","Resource":"{0}/*"}}]}}', bucket_arn)

aws.s3.BucketPolicy("bucket-policy",
    bucket=bucket_name,
    policy=policy_document,
    opts=pulumi.ResourceOptions(depends_on=[pab])
)

aws.s3.BucketObject("index-html",
    bucket=bucket_name,
    key="index.html",
    content="<h1>Hello from Pulumi!</h1>",
    content_type="text/html"
)

pulumi.export("bucket_name", bucket_name)
pulumi.export("bucket_arn", bucket_arn)
pulumi.export("website_url", website.website_endpoint)