# Presentation Notes

## Feature Summary
- AI marketing campaign for managers
- Semantic search for customers
- Auto embedding updates when menu items change

## Demo Flow

### 1. Manager Marketing Campaign
1. Log in as a manager.
2. Open **Marketing Campaigns** in the Manager Dashboard.
3. Enter the allowed test phone number: `7352075812`.
4. Click **Preview Message**.
5. Show that the message is personalized from restaurant order history.
6. Click **Send SMS** once to demonstrate Twilio delivery.

### 2. Customer Semantic Search
1. Open the customer menu page.
2. Type a query such as `paneer` or `biryani`.
3. Show the ranked results returned by semantic search.
4. Add one item to cart to show the result is usable in the UI.

## Key Implementation Points
- Marketing messages use OpenAI `gpt-5.4-nano`.
- SMS is restricted to `7352075812` for safe demo/testing.
- Semantic search uses embeddings generated from menu dish names.
- New dish creation and dish name updates automatically refresh embeddings.

## Suggested Talk Track
- "We generate a personalized restaurant SMS based on order history."
- "We also use semantic search so customers can search by intent, not exact keywords."
- "Embeddings are updated automatically when menu data changes."
