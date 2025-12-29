// Общие функции для всех страниц

$(document).ready(function() {
    // Инициализация тултипов Bootstrap
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Проверка сессии пользователя
    checkUserSession();

    // Обработка всплывающих сообщений
    showFlashMessages();

    // Инициализация форм
    initForms();
});

// Проверка сессии пользователя
function checkUserSession() {
    // Можно добавить периодическую проверку сессии
    // Например, через каждые 5 минут
    setInterval(function() {
        // Логика проверки сессии
    }, 300000);
}

// Показ всплывающих сообщений
function showFlashMessages() {
    // Проверяем наличие сообщений в localStorage
    const flashMessage = localStorage.getItem('flashMessage');
    if (flashMessage) {
        try {
            const message = JSON.parse(flashMessage);
            showNotification(message.text, message.type);
            localStorage.removeItem('flashMessage');
        } catch (e) {
            console.error('Ошибка парсинга flash message:', e);
        }
    }
}

// Показать уведомление
function showNotification(message, type = 'info') {
    const alertClass = {
        'success': 'alert-success',
        'error': 'alert-danger',
        'warning': 'alert-warning',
        'info': 'alert-info'
    }[type] || 'alert-info';

    const notification = `
        <div class="alert ${alertClass} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;

    // Добавляем в начало страницы
    $('.container').prepend(notification);

    // Автоматическое скрытие через 5 секунд
    setTimeout(function() {
        $('.alert').alert('close');
    }, 5000);
}

// Инициализация форм
function initForms() {
    // Добавляем обработчик для всех форм с валидацией
    $('form.needs-validation').on('submit', function(event) {
        if (!this.checkValidity()) {
            event.preventDefault();
            event.stopPropagation();
        }
        $(this).addClass('was-validated');
    });

    // Кастомная валидация для паролей
    $('input[type="password"]').on('input', function() {
        const password = $(this).val();
        const confirmPassword = $('#confirm_password');

        if (confirmPassword.length && password !== confirmPassword.val()) {
            confirmPassword[0].setCustomValidity('Пароли не совпадают');
        } else {
            confirmPassword[0].setCustomValidity('');
        }
    });
}

// Функция для сохранения flash сообщения
function setFlashMessage(text, type = 'info') {
    localStorage.setItem('flashMessage', JSON.stringify({ text, type }));
}

// Функция для загрузки данных с индикатором загрузки
function loadWithLoader(url, callback, errorCallback) {
    // Показать индикатор загрузки
    const loader = `
        <div class="text-center py-4">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Загрузка...</span>
            </div>
            <p class="mt-2">Загрузка...</p>
        </div>
    `;

    const target = $('.loader-target') || $('body');
    target.html(loader);

    // Загрузка данных
    $.get(url)
        .done(function(data) {
            if (callback) callback(data);
        })
        .fail(function(xhr) {
            console.error('Ошибка загрузки:', xhr);
            if (errorCallback) {
                errorCallback(xhr);
            } else {
                showNotification('Ошибка загрузки данных', 'error');
            }
        })
        .always(function() {
            // Скрыть индикатор загрузки
            $('.spinner-border').remove();
        });
}

// Функция для отправки формы с обработкой ошибок
function submitForm(formId, successCallback, errorCallback) {
    const form = $('#' + formId);
    const formData = new FormData(form[0]);

    $.ajax({
        url: form.attr('action'),
        type: form.attr('method') || 'POST',
        data: formData,
        processData: false,
        contentType: false,
        success: function(response) {
            if (successCallback) {
                successCallback(response);
            }
        },
        error: function(xhr) {
            if (errorCallback) {
                errorCallback(xhr);
            } else {
                showNotification('Ошибка отправки формы: ' +
                    (xhr.responseJSON?.error || 'Неизвестная ошибка'), 'error');
            }
        }
    });
}

// Функция для обновления содержимого страницы без перезагрузки
function updatePageContent(url, targetSelector) {
    loadWithLoader(url, function(data) {
        $(targetSelector).html(data);
        // Инициализируем компоненты после загрузки
        initForms();
        showFlashMessages();
    });
}

// Функция для отображения модального окна
function showModal(title, content, buttons = []) {
    const modalId = 'dynamicModal';
    let modal = $('#' + modalId);

    if (modal.length === 0) {
        modal = $(`
            <div class="modal fade" id="${modalId}" tabindex="-1">
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title"></h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body"></div>
                        <div class="modal-footer"></div>
                    </div>
                </div>
            </div>
        `).appendTo('body');
    }

    modal.find('.modal-title').text(title);
    modal.find('.modal-body').html(content);

    const footer = modal.find('.modal-footer');
    footer.empty();

    buttons.forEach(button => {
        footer.append(`
            <button type="button" class="btn ${button.class || 'btn-secondary'}"
                    data-bs-dismiss="${button.dismiss !== false ? 'modal' : ''}">
                ${button.text}
            </button>
        `).find('button:last').click(button.click);
    });

    new bootstrap.Modal(modal[0]).show();
}

// Функция для отображения подтверждения
function showConfirmation(title, message, confirmCallback, cancelCallback) {
    showModal(title, `
        <p>${message}</p>
    `, [
        {
            text: 'Отмена',
            class: 'btn-secondary',
            click: cancelCallback
        },
        {
            text: 'Подтвердить',
            class: 'btn-danger',
            click: confirmCallback
        }
    ]);
}

// Функция для отображения прогресса
function showProgress(message, progress = 0) {
    const progressId = 'progressModal';
    let progressModal = $('#' + progressId);

    if (progressModal.length === 0) {
        progressModal = $(`
            <div class="modal fade" id="${progressId}" tabindex="-1" data-bs-backdrop="static">
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title"></h5>
                        </div>
                        <div class="modal-body">
                            <div class="progress">
                                <div class="progress-bar progress-bar-striped progress-bar-animated"
                                     style="width: 0%"></div>
                            </div>
                            <p class="mt-2 text-center progress-message"></p>
                        </div>
                    </div>
                </div>
            </div>
        `).appendTo('body');
    }

    progressModal.find('.modal-title').text('Выполнение операции');
    progressModal.find('.progress-message').text(message);
    progressModal.find('.progress-bar').css('width', progress + '%');

    const modal = new bootstrap.Modal(progressModal[0]);
    modal.show();

    return {
        update: function(newProgress, newMessage) {
            progressModal.find('.progress-bar').css('width', newProgress + '%');
            if (newMessage) {
                progressModal.find('.progress-message').text(newMessage);
            }
        },
        hide: function() {
            modal.hide();
        }
    };
}

// Экспорт функций в глобальную область видимости
window.showNotification = showNotification;
window.setFlashMessage = setFlashMessage;
window.loadWithLoader = loadWithLoader;
window.submitForm = submitForm;
window.updatePageContent = updatePageContent;
window.showModal = showModal;
window.showConfirmation = showConfirmation;
window.showProgress = showProgress;