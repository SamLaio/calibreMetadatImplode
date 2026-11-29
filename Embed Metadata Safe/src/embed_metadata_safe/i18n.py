from dataclasses import dataclass

"""Plugin-local gettext, installed by calibre when loading this ZIP."""
def _(message):
    return message


try:
    load_translations()
except NameError:
    pass

tr = _

@dataclass(frozen=True)
class Texts:
    action_label: str
    action_tooltip: str
    window_title: str
    cancel_button_label: str
    settings_title: str
    settings_help: str
    mode_section_title: str
    mode_epub_only_label: str
    mode_selectable_formats_label: str
    mode_epub_only_description: str
    mode_selectable_formats_description: str
    no_books_selected_title: str
    no_books_selected_body: str
    preparing_progress: str
    checking_progress_prefix: str
    checking_progress_template: str
    embedding_progress_template: str
    operation_cancelled: str
    summary_selected: str
    summary_repaired: str
    summary_processed: str
    summary_errors: str
    more_errors_template: str
    error_title: str
    info_title: str
    format_dialog_title: str
    format_dialog_body: str
    format_dialog_empty: str
    format_dialog_none_selected: str
    format_enum_error_template: str
    repair_error_template: str
    embed_error_template: str
    unknown_title: str
    working: str


def build_texts() -> Texts:
    return Texts(
        action_label=tr('Embed metadata'),
        action_tooltip=tr('Repair malformed EPUB calibre:user_metadata before embedding metadata'),
        window_title=tr('Embed Metadata Safe'),
        cancel_button_label=tr('Cancel'),
        settings_title=tr('Embed Metadata Safe'),
        settings_help=tr('Choose how this action processes formats.'),
        mode_section_title=tr('Processing mode'),
        mode_epub_only_label=tr('EPUB only'),
        mode_selectable_formats_label=tr('Selectable formats'),
        mode_epub_only_description=tr('Repair and embed metadata only for EPUB files.'),
        mode_selectable_formats_description=tr('You will choose which formats to process when running the action.'),
        no_books_selected_title=tr('Embed Metadata Safe'),
        no_books_selected_body=tr('Please select one or more books first.'),
        preparing_progress=tr('Preparing metadata...'),
        checking_progress_prefix=tr('Checking metadata...'),
        checking_progress_template=tr('Checking metadata: {index}/{total}'),
        embedding_progress_template=tr('Embedding metadata: {done}/{total} - {title}'),
        operation_cancelled=tr('Operation cancelled.'),
        summary_selected=tr('Selected books: {count}'),
        summary_repaired=tr('EPUB formats repaired: {count}'),
        summary_processed=tr('Books processed: {count}'),
        summary_errors=tr('Errors: {count}'),
        more_errors_template=tr('... and {count} more.'),
        error_title=tr('Error'),
        info_title=tr('Done'),
        format_dialog_title=tr('Choose formats'),
        format_dialog_body=tr('Select the formats to process:'),
        format_dialog_empty=tr('No usable formats were found in the selected books.'),
        format_dialog_none_selected=tr('Please select at least one format.'),
        format_enum_error_template=tr('Book {book_id}: could not enumerate formats: {error}'),
        repair_error_template=tr('Book {book_id} [{fmt}]: error while repairing EPUB: {error}'),
        embed_error_template=tr('{title} [{fmt}]\n{traceback}'),
        unknown_title=tr('Unknown title'),
        working=tr('Working'),
    )
