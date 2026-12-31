[Back to the README](../../README.md)

# The running example

Examples in this guide use one imaginary system, so that each idea is shown on the same thing.

**Docs Helper** is a support agent for a fictional product, *Acme Widgets*. It:

1. Answers product questions using a small knowledge base of help articles (retrieval).
2. Can call one tool, `get_order_status(order_id: str)`, to look up an order. The model supplies only `order_id`. The tool gets the caller's identity from the authenticated session, which the model cannot set or change.
3. Must refuse requests outside its scope, such as giving legal advice or revealing other customers' orders.

The model behind it is deliberately unspecified. Anything that can take a prompt and return text or tool calls will do.
