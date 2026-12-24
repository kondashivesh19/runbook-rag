# Integrations

## Retry failed webhook deliveries

Webhook delivery retries are automatic for three attempts over 30 minutes. After that, choose Retry in the delivery log. Manual retry creates a new attempt with the original event identifier.

## Rotate a webhook signing secret

Create a replacement signing secret in Integration Settings. Keep the previous secret enabled during the 24-hour overlap and update the receiver to accept both secrets. Disable the old secret once successful deliveries appear.

## Set up a Slack notification

Connect Slack from Integration Settings and choose a channel. The account authorizing the connection must be able to post in that channel. Private channels require an explicit invitation for the notification app.
