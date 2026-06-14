#!/usr/bin/env python3
"""Create DynamoDB table for deduplication.

Usage: python create_ddb.py <table-name>
"""
import sys
import boto3
from botocore.exceptions import ClientError


def create_table(table_name):
    client = boto3.client('dynamodb')
    try:
        resp = client.create_table(
            TableName=table_name,
            AttributeDefinitions=[{'AttributeName': 'error_key', 'AttributeType': 'S'}],
            KeySchema=[{'AttributeName': 'error_key', 'KeyType': 'HASH'}],
            BillingMode='PAY_PER_REQUEST',
        )
        waiter = client.get_waiter('table_exists')
        waiter.wait(TableName=table_name)
        print(f"Table created and active: {table_name}")
    except ClientError as e:
        if e.response.get('Error', {}).get('Code') == 'ResourceInUseException':
            print(f"Table {table_name} already exists")
        else:
            raise


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python create_ddb.py <table-name>')
        sys.exit(2)
    create_table(sys.argv[1])
