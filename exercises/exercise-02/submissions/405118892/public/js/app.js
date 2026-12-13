document.querySelectorAll('.chapter__toggle').forEach(function (btn) {
    btn.addEventListener('click', function () {
        var body = document.getElementById(btn.getAttribute('aria-controls'));
        var open = btn.getAttribute('aria-expanded') === 'true';

        btn.setAttribute('aria-expanded', String(!open));
        btn.querySelector('.chapter__arrow').textContent = open ? '＋' : '－';
        body.hidden = open;
        btn.closest('.pin').classList.toggle('is-open', !open);
    });
});
