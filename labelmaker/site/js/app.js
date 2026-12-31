/* Page behaviour added around the original configurator script. */
$(function () {
  var sheet = document.querySelector('#printOutTable tbody');
  var dialog = $('#configuratorMain');

  // Print and Clear only do something once the sheet has labels.
  function syncToolbar() {
    var empty = !sheet.querySelector('td');
    $('#btnPrintPage, #btnRestartApp').prop('disabled', empty);
    $('#toolbarHint').text(empty ? 'Add a label to enable printing.' : 'Printing clears the sheet.');
  }
  new MutationObserver(syncToolbar).observe(sheet, { childList: true, subtree: true });
  syncToolbar();

  // Vendor buttons: keyboard activation lands on the button, the script listens on the image.
  $('#vendors button').on('click', function (e) {
    if (e.target === this) { $(this).find('img').trigger('click'); }
  });

  // Enter used to submit the form natively, which reloaded the page and lost the sheet.
  dialog.on('keydown', 'input[type="text"]', function (e) {
    if (e.which === 13) {
      e.preventDefault();
      $('#addNewDisk').trigger('click');
    }
  });

  // Do not show empty fields as errors before anything has been typed.
  dialog.on('show.bs.modal', function () { dialog.addClass('pristine'); });
  dialog.on('input', 'input', function () { dialog.removeClass('pristine'); });
  $('#addNewDisk').on('click', function () { dialog.removeClass('pristine'); });
});
