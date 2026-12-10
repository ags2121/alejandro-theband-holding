# Mailing-list signup: the V2 site's form POSTs {"email": ..., "website": ""} to this
# Lambda's function URL; it publishes the address to the alejandro-signup SNS topic,
# which emails it to the band. CORS is set on the function URL, not here.
# Deploy: zip signup_lambda.py and `aws lambda update-function-code --function-name alejandro-signup`.
import json, os, re, boto3

sns = boto3.client("sns")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
    except ValueError:
        return {"statusCode": 400}
    email = str(body.get("email", "")).strip()[:254]
    if body.get("website"):  # honeypot field, hidden from people; bots fill it in
        return {"statusCode": 204}
    if not EMAIL.match(email):
        return {"statusCode": 400}
    sns.publish(
        TopicArn=os.environ["TOPIC_ARN"],
        Subject="alejandro mailing list signup",
        Message=f"new mailing list signup: {email}",
    )
    return {"statusCode": 204}


if __name__ == "__main__":
    # ponytail: self-check of the validation paths only (no SNS call)
    assert handler({"body": "not json"}, None) == {"statusCode": 400}
    assert handler({"body": '{"email": "nope"}'}, None) == {"statusCode": 400}
    assert handler({"body": '{"email": "a@b.co", "website": "x"}'}, None) == {"statusCode": 204}
    print("ok")
