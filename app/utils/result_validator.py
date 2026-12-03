
import json


def parse_agent_result(
    result: str,
    result_type: str
):
    """
    Convert an agent's JSON string into a Python dictionary
    and validate its structure and price.
    """

    try:
        data = json.loads(result)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"{result_type} Agent returned invalid JSON: {error}"
        )

    if not isinstance(data, dict):
        raise ValueError(
            f"{result_type} Agent must return a JSON object."
        )

    if data.get("status") == "not_found":

        return {
            "status": "not_found",
            result_type: None
        }

    if data.get("status") != "success":
        raise ValueError(
            f"{result_type} Agent returned an unknown status."
        )

    item = data.get(result_type)

    if not isinstance(item, dict):
        raise ValueError(
            f"{result_type} details are missing."
        )

    # Validate the price field
    price_field = (
        "price" if result_type == "flight" else "total_price"
    )

    price = item.get(price_field)

    if isinstance(price, bool) or not isinstance(price, (int, float)):
        raise ValueError(
            f"Invalid {result_type} price."
        )

    if price < 0:
        raise ValueError(
            f"{result_type} price cannot be negative."
        )

    return {
        "status": "success",
        result_type: item
    }
