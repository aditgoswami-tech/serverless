# Serverless Resume API on AWS

A serverless REST API built with **AWS SAM**, **Amazon API Gateway**, **AWS Lambda (Python 3.12)**, and **Amazon DynamoDB** that serves structured resume data behind an API key and usage plan.

## Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/profile` | Personal information & summary |
| `GET` | `/experience` | Work experience entries |
| `GET` | `/education` | Education history |
| `GET` | `/skills` | Technical & soft skills |
| `GET` | `/resume` | Full aggregated resume |

## Deploy

```bash
sam build
sam deploy --guided
```

## Seed DynamoDB

```bash
TABLE_NAME=$(aws cloudformation describe-stacks   --stack-name <your-stack-name>   --query "Stacks[0].Outputs[?OutputKey=='TableName'].OutputValue"   --output text)

TABLE_NAME="$TABLE_NAME" python3 scripts/seed_dynamodb.py
```

## Test

```bash
KEY_ID=$(aws cloudformation describe-stacks   --stack-name <your-stack-name>   --query "Stacks[0].Outputs[?OutputKey=='ApiKeyId'].OutputValue"   --output text)

API_KEY=$(aws apigateway get-api-key --api-key "$KEY_ID" --include-value --query "value" --output text)
BASE_URL=$(aws cloudformation describe-stacks   --stack-name <your-stack-name>   --query "Stacks[0].Outputs[?OutputKey=='ApiBaseUrl'].OutputValue"   --output text)

# Expect 403 without API key
curl -i "$BASE_URL/profile"

# Expect 200 with API key
curl -H "x-api-key: $API_KEY" "$BASE_URL/resume"
```

## Clean Up

```bash
sam delete
```
