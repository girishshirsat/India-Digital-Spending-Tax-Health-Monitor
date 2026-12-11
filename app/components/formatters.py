def format_rupees(value):
    if value >= 1e12:
        return f"₹{value / 1e12:.2f} lakh crore"
    elif value >= 1e7:
        return f"₹{value / 1e7:.2f} crore"
    else:
        return f"₹{value:,.2f}"


def format_transactions(value):
    if value >= 1e7:
        return f"{value / 1e7:.2f} crore"
    elif value >= 1e5:
        return f"{value / 1e5:.2f} lakh"
    else:
        return f"{value:,.0f}"



def pretty_state(name):
    if name == "All states":
        return name
    return name.title().replace(" And ", " and ")