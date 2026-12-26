'use strict';



// element toggle function
const elementToggleFunc = function (elem) { elem.classList.toggle("active"); }



// sidebar variables
const sidebar = document.querySelector("[data-sidebar]");
const sidebarBtn = document.querySelector("[data-sidebar-btn]");

// sidebar toggle functionality for mobile
sidebarBtn.addEventListener("click", function () { elementToggleFunc(sidebar); });



// custom select variables
const select = document.querySelector("[data-select]");
const selectItems = document.querySelectorAll("[data-select-item]");
const selectValue = document.querySelector("[data-selecct-value]");
const filterBtn = document.querySelectorAll("[data-filter-btn]");

select.addEventListener("click", function () { elementToggleFunc(this); });

// add event in all select items
for (let i = 0; i < selectItems.length; i++) {
  selectItems[i].addEventListener("click", function () {

    let selectedValue = this.innerText.toLowerCase();
    selectValue.innerText = this.innerText;
    elementToggleFunc(select);
    filterFunc(selectedValue);

  });
}


const filterItems = document.querySelectorAll("[data-filter-item]");

const filterFunc = function (selectedValue) {

  for (let i = 0; i < filterItems.length; i++) {

    if (selectedValue === "all") {
      filterItems[i].classList.add("active");
    } else if (selectedValue === filterItems[i].dataset.category) {
      filterItems[i].classList.add("active");
    } else {
      filterItems[i].classList.remove("active");
    }

  }

}


let lastClickedBtn = filterBtn[0];

for (let i = 0; i < filterBtn.length; i++) {

  filterBtn[i].addEventListener("click", function () {

    let selectedValue = this.innerText.toLowerCase();
    selectValue.innerText = this.innerText;
    filterFunc(selectedValue);

    lastClickedBtn.classList.remove("active");
    this.classList.add("active");
    lastClickedBtn = this;

  });

}




const form = document.querySelector("#contactForm");
if (form) {
  const files = Array.from(form.querySelectorAll("[data-contact-attachment]"));
  const error = form.querySelector("#attachmentError");
  const allowedExtension = /\.(pdf|docx|xlsx|txt|csv|png|jpe?g|webp)$/i;
  const maxTotalBytes = 10000000;
  function validateAttachments() {
    let total = 0;
    let firstInvalid = null;
    let reason = "";
    files.forEach(input => input.setCustomValidity(""));
    for (const input of files) {
      for (const file of Array.from(input.files || [])) {
        total += file.size;
        if (!allowedExtension.test(file.name) && !firstInvalid) {
          firstInvalid = input;
          reason = "Choose PDF, DOCX, XLSX, TXT, CSV, PNG, JPG or WEBP files only.";
        }
        if (total > maxTotalBytes && !firstInvalid) {
          firstInvalid = input;
          reason = "Attachments must be 10 MB or less in total.";
        }
      }
    }
    if (firstInvalid) firstInvalid.setCustomValidity(reason);
    if (error) error.textContent = reason;
    return !firstInvalid;
  }
  files.forEach(input => input.addEventListener("change", validateAttachments));
  form.addEventListener("submit", function (event) {
    if (!validateAttachments()) {
      event.preventDefault();
      form.reportValidity();
    }
  });
}

// page navigation variables
const navigationLinks = document.querySelectorAll("[data-nav-link]");
const pages = document.querySelectorAll("[data-page]");

// add event to all nav link
for (let i = 0; i < navigationLinks.length; i++) {
  navigationLinks[i].addEventListener("click", function () {

    for (let i = 0; i < pages.length; i++) {
      if (this.innerHTML.toLowerCase() === pages[i].dataset.page) {
        pages[i].classList.add("active");
        navigationLinks[i].classList.add("active");
        window.scrollTo(0, 0);
      } else {
        pages[i].classList.remove("active");
        navigationLinks[i].classList.remove("active");
      }
    }

  });
}
