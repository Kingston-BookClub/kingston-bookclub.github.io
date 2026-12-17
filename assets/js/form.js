/* Sends the contact / suggestion forms in the background and shows the result
   on the page. Without JavaScript the form still posts to Formspree normally. */
document.querySelectorAll("form[data-ajax]").forEach(function (form) {
  var status = form.querySelector(".form-status");
  var button = form.querySelector("button[type=submit]");

  function show(text, kind) {
    status.textContent = text;
    status.className = "form-status" + (kind ? " " + kind : "");
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    button.disabled = true;
    show("Sending…");
    fetch(form.action, {
      method: "POST",
      body: new FormData(form),
      headers: { Accept: "application/json" }
    }).then(function (r) {
      if (r.ok) {
        form.reset();
        show(form.dataset.success || "Thank you — your message has been sent.", "ok");
        return;
      }
      return r.json().catch(function () { return {}; }).then(function (d) {
        var why = (d.errors || []).map(function (x) { return x.message; }).join(" ");
        show("Sorry, that didn't go through. " + why, "error");
      });
    }).catch(function () {
      show("Sorry, we couldn't reach the server. Please check your connection and try again.", "error");
    }).then(function () { button.disabled = false; });
  });
});
