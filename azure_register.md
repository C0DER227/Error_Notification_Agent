# Azure AD app registration (client credentials) for Microsoft Graph Mail.Send

Follow these steps to register an app, create a client secret, grant `Mail.Send` application permission, and collect values for the Lambda environment variables.

1. Sign in with an admin account:

```bash
az login
```

2. Create the application:

```bash
az ad app create --display-name "ErrNotificationAgent" --available-to-other-tenants false
```

This returns JSON containing `appId` (the client id) and `id` (object id). Save `appId`.

3. Create a service principal for the app (so credentials can be used):

```bash
az ad sp create --id <appId>
```

4. Add the Microsoft Graph application permission `Mail.Send` (application-level):

```bash
az ad app permission add --id <appId> --api 00000003-0000-0000-c000-000000000000 --api-permissions Mail.Send=Role
```

5. Grant admin consent for the permission (requires an admin):

```bash
az ad app permission admin-consent --id <appId>
```

6. Create a client secret and copy the value now (it will not be shown again):

```bash
az ad app credential reset --id <appId> --append --display-name "lambda-secret"
```

The output includes the `password` — copy it and store it securely. You'll need:

- `GRAPH_CLIENT_ID` = appId
- `GRAPH_CLIENT_SECRET` = password
- `GRAPH_TENANT_ID` = your tenant id (get via `az account show --query tenantId -o tsv`)

Notes
- Ensure you add the **application** permission `Mail.Send` (not delegated) and you run the admin consent step.
- Set `GRAPH_SENDER` to a mailbox that exists and can send mail (for example the userPrincipalName of a service mailbox). If your app needs to send as another user, ensure you granted appropriate send-as rights.
