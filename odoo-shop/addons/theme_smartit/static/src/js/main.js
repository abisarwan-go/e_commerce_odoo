function bindServiceCards() {
    document.querySelectorAll(".smartit-service-card").forEach((card) => {
        if (card.dataset.bound === "1") {
            return;
        }
        card.dataset.bound = "1";
        card.addEventListener("mouseenter", () => card.classList.add("is-hovered"));
        card.addEventListener("mouseleave", () => card.classList.remove("is-hovered"));
    });
}

function bindContactForm() {
    const contactForm = document.getElementById("contactus_form");
    if (!contactForm || contactForm.dataset.preFill !== "false") {
        return;
    }
    contactForm.querySelectorAll("input:not([type='hidden']), textarea").forEach((field) => {
        if (!["email_to", "website_form_signature"].includes(field.name)) {
            field.value = "";
            field.defaultValue = "";
        }
    });
}

function initSmartitSite() {
    bindServiceCards();
    bindContactForm();
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initSmartitSite);
} else {
    initSmartitSite();
}
