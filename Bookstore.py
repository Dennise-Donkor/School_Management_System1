customer_name = " JANE DOE "

clean_name = customer_name.strip()

lowercase_name = clean_name.lower()

titlecase_name = clean_name.title()

book_title = "the little prince"

formatted_title = book_title.capitalize()

product_code = "bk-457-nOVEL"

uppercase_code = product_code.upper()

new_separator_code = uppercase_code.replace("-", "/")

review = "This book is great. I love this book."

book_count = review.lower().count("book")

serial_number = "abc123xyz"

has_digits = any(char.isdigit() for char in serial_number)

print(f"Clean Name:{clean_name}")
print(f"Lowercase Name: {lowercase_name}")
print(f"Title Case Name: {titlecase_name}")
print(f"Formatted Book Title: {formatted_title}")
print(f"Uppercase Product Code: {uppercase_code}")
print(f"New Separator Code: {new_separator_code}")
print(f"Number of times 'book' appears in review: {book_count}")
print(f"Serial Number Contains Digits: {has_digits}")
