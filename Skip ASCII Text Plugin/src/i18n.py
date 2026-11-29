"""Plugin-local gettext, installed by calibre when loading this ZIP."""
def _(message):
    return message


try:
    load_translations()
except NameError:
    pass
