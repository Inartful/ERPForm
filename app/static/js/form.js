// static/js/form.js

const tzTemplateJson = {
    time: Date.now(),
    blocks: [
        {
            type: "header",
            data: {
                text: "Техническое задание",
                level: 1
            }
        },
        {
            type: "header",
            data: {
                text: "1. Цель доработки",
                level: 2
            }
        },
        {
            type: "paragraph",
            data: {
                text: "Кратко сформулируйте, зачем нужна доработка, чего ожидается достичь."
            }
        },
        {
            type: "header",
            data: {
                text: "2. Текущее поведение системы",
                level: 2
            }
        },
        {
            type: "paragraph",
            data: {
                text: "Опишите, как работает система сейчас. Укажите конкретные формы, документы, регистры, которые затрагиваются."
            }
        },
        {
            type: "header",
            data: {
                text: "3. Описание желаемого поведения",
                level: 2
            }
        },
        {
            type: "paragraph",
            data: {
                text: "Детализируйте, как должна работать система после доработки. Что должно происходить, какие данные изменяются, где появляется новый функционал."
            }
        },
        {
            type: "header",
            data: {
                text: "4. Примеры сценариев использования",
                level: 2
            }
        },
        {
            type: "paragraph",
            data: {
                text: "Опишите пошагово один или два конкретных сценария использования — кто, что делает, какой результат."
            }
        },
        {
            type: "header",
            data: {
                text: "5. Ограничения и особенности",
                level: 2
            }
        },
        {
            type: "paragraph",
            data: {
                text: "Укажите ограничения по реализации, важные технические особенности, которые стоит учесть (например, конфигурация не на поддержке, требуется совместимость с другими доработками и т.п.)."
            }
        },
        {
            type: "header",
            data: {
                text: "6. Дополнительные замечания",
                level: 2
            }
        },
        {
            type: "paragraph",
            data: {
                text: "Любые другие важные детали: терминология, согласования, ожидания по срокам и т.д."
            }
        }
    ]
};

const STORAGE_KEY = "tz_editor_content_json";
const fieldsToSave = [
    "company",
    "contact",
    "phone",
    "email",
    "config",
    "description",
    "technical_textarea"
];

function beforeUnloadHandler(e) {
    e.preventDefault();
    e.returnValue = "";
}

// Автоматически установить dark/light
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
document.documentElement.classList.add(isDark ? 'dark' : 'light');

document.addEventListener("DOMContentLoaded", () => {

    const form = document.querySelector("form");
    const siteKey = form.dataset.siteKey;
    const startTime = Date.now();

    const tokenInput = document.createElement("input");
    tokenInput.type = "hidden";
    tokenInput.name = "js_token";
    tokenInput.value = "valid";
    form.appendChild(tokenInput);

    const editor = new EditorJS({
        holder: 'editorjs',
        i18n: {
            messages: {
                ui: {
                    blockTunes: {
                        toggler: {
                            "Click to tune": "Нажмите для настройки",
                            "or drag to move": "или перетащите для перемещения"
                        },
                    },
                    inlineToolbar: {
                        converter: {
                            "Convert to": "Преобразовать в"
                        }
                    },
                    toolbar: {
                        toolbox: {
                            Add: "Добавить",
                        }
                    }
                },
                toolNames: {
                    Text: "Текст",
                    Heading: "Заголовок",
                    List: "Список"
                },
                tools: {
                    header: {
                        "Header": "Заголовок",
                        "Enter header": "Введите заголовок",
                        "Heading 1": "Заголовок 1",
                        "Heading 2": "Заголовок 2",
                        "Heading 3": "Заголовок 3",
                        "Heading 4": "Заголовок 4",
                        "Heading 5": "Заголовок 5",
                        "Heading 6": "Заголовок 6"
                    },
                    list: {
                        "Ordered": "Нумерованный",
                        "Unordered": "Маркированный"
                    }
                },
                blockTunes: {
                    delete: {
                        "Delete": "Удалить"
                    },
                    moveUp: {
                        "Move up": "Поднять"
                    },
                    moveDown: {
                        "Move down": "Опустить"
                    }
                }
            }
        },
        placeholder: 'Начните писать техническое задание...',
        tools: {
            header: {
                class: Header,
                config: {
                    placeholder: 'Введите заголовок'
                },
                toolbox: {
                    title: 'Заголовок'
                },
                inlineToolbar: true
            },
            list: {
                class: NestedList,
                inlineToolbar: true,
                toolbox: {
                    title: 'Список'
                },
                config: {
                    defaultStyle: 'unordered'
                }
            }
        },
        onReady: () => {
            const savedData = sessionStorage.getItem(STORAGE_KEY);
            if (savedData && typeof savedData === "string" && savedData.trim().startsWith("{")) {
                try {
                    editor.render(JSON.parse(savedData));
                } catch (e) {
                    console.error("Ошибка при загрузке данных Editor.js:", e);
                }
            } else {
                editor.render(tzTemplateJson);
            }
        },
        onChange: async () => {
            try {
                const content = await editor.save();
                sessionStorage.setItem(STORAGE_KEY, JSON.stringify(content));
            } catch (e) {
                console.error("Ошибка сохранения Editor.js:", e);
            }
        }

    });

    //Маска номера
    Inputmask({
        mask: "+7 (999) 999-99-99",
        showMaskOnHover: false,
        showMaskOnFocus: true,
        clearIncomplete: true
    }).mask(document.querySelector("input[name='phone']"));

    //Сброс шаблона
    document.getElementById("reset-template").addEventListener("click", async () => {
        await editor.render(tzTemplateJson);
        sessionStorage.setItem(STORAGE_KEY, JSON.stringify(tzTemplateJson));
    });

    fieldsToSave.forEach((name) => {
        const el = document.querySelector(`[name='${name}']`);
        if (!el) return;

        // Восстанавливаем значение из sessionStorage
        const saved = sessionStorage.getItem(`form_${name}`);
        if (saved) el.value = saved;

        // Сохраняем при вводе
        el.addEventListener("input", () => {
            sessionStorage.setItem(`form_${name}`, el.value);
        });
    });

    //////////////////
    //Отправка формы//
    //////////////////
    form.addEventListener("submit", (e) => {
        e.preventDefault();

        const submitButton = form.querySelector("button[type='submit']");
        submitButton.disabled = true;
        submitButton.classList.add("opacity-50", "cursor-not-allowed");
        submitButton.innerHTML = `<span>Отправка...</span>
        <svg class="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path>
        </svg>`;

        form.querySelectorAll("input[name='g_recaptcha_response']").forEach(el => el.remove());
        const elapsed = Date.now() - startTime;

        const hiddenTimeInput = document.createElement("input");
        hiddenTimeInput.type = "hidden";
        hiddenTimeInput.name = "form_time";
        hiddenTimeInput.value = elapsed;
        form.appendChild(hiddenTimeInput);

        grecaptcha.ready(() => {
            grecaptcha.execute(siteKey, { action: "submit" }).then((token) => {
                const tokenInput = document.createElement("input");
                tokenInput.type = "hidden";
                tokenInput.name = "g_recaptcha_response";
                tokenInput.value = token;
                form.appendChild(tokenInput);

                editor.save().then(async (data) => {
                    document.getElementById("technical_text_hidden").value = JSON.stringify(data);

                    const formData = new FormData(form);

                    try {
                        const response = await fetch("/submit", {
                            method: "POST",
                            body: formData,
                        });

                        const contentType = response.headers.get("content-type") || "";
                        const isJson = contentType.includes("application/json");
                        const result = isJson ? await response.json() : {};

                        if (response.ok && result.status === "success") {
                            window.dispatchEvent(new CustomEvent("toast", {
                                detail: {
                                    message: result.message || "Заявка успешно отправлена.",
                                    type: "success"
                                }
                            }));

                        } else {
                            window.dispatchEvent(new CustomEvent("toast", {
                                detail: {
                                    message: result.message || "Ошибка при отправке формы.",
                                    type: "error"
                                }
                            }));
                        }
                    } catch (err) {
                        console.error(err);
                        window.dispatchEvent(new CustomEvent("toast", {
                            detail: { message: "Сетевая ошибка при отправке формы.", type: "error" }
                        }));
                    } finally {
                        submitButton.disabled = false;
                        submitButton.classList.remove("opacity-50", "cursor-not-allowed");
                        submitButton.innerHTML = `<span>Отправить</span>`;
                        window.removeEventListener("beforeunload", beforeUnloadHandler);
                        fieldsToSave.forEach((name) => sessionStorage.removeItem(`form_${name}`));
                        sessionStorage.removeItem(STORAGE_KEY);
                    }
                });
            });
        });
    });


    //////////////////// 
    //Улучшение текста//
    ////////////////////
    const enhanceBtn = document.getElementById("enhance-ai");
    const originalBtnContent = enhanceBtn.innerHTML;

    enhanceBtn.addEventListener("click", async () => {
        // Блокируем кнопку и меняем текст
        enhanceBtn.disabled = true;
        enhanceBtn.innerHTML = `<span>Обработка...</span> <svg class="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path>
    </svg>`;

        const contentJson = await editor.save();
        const description = document.querySelector("textarea[name='description']").value;
        const config = document.querySelector("input[name='config']").value;
        try {
            // Получаем капчу перед отправкой
            const token = await new Promise((resolve, reject) => {
                grecaptcha.ready(() => {
                    grecaptcha.execute(siteKey, { action: "enhance" }).then(resolve).catch(reject);
                });
            });

            const response = await fetch("/enhance", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    g_recaptcha_response: token,
                    editorjson: contentJson,
                    description: description,
                    config: config
                })
            });

            try {
                const contentType = response.headers.get("content-type") || "";
                const isJson = contentType.includes("application/json");
                const data = isJson ? await response.json() : null;

                if (response.ok && data?.status === "success") {
                    if (data.data?.enhanced_json) {
                        await editor.render(data.data.enhanced_json);

                        // Принудительно сохранить в sessionStorage
                        try {
                            const updatedContent = await editor.save();
                            sessionStorage.setItem(STORAGE_KEY, JSON.stringify(updatedContent));
                        } catch (e) {
                            console.error("Ошибка при сохранении обновлённого текста:", e);
                        }
                    } else {
                        window.dispatchEvent(new CustomEvent("toast", {
                            detail: { message: data.message || "Готово", type: "success", html: true }
                        }));
                    }
                } else {
                    // Ошибка от сервера
                    window.dispatchEvent(new CustomEvent("toast", {
                        detail: {
                            message: data?.message || "Ошибка при обработке запроса.",
                            type: "error"
                        }
                    }));
                }
            } catch (error) {
                window.dispatchEvent(new CustomEvent("toast", {
                    detail: { message: "Произошла сетевая ошибка.", type: "error" }
                }));
            }

        } finally {
            // Разблокируем кнопку и возвращаем оригинальный текст
            enhanceBtn.disabled = false;
            enhanceBtn.innerHTML = originalBtnContent;
        }
    });

    //////////////// 
    //Скачать Word//
    ////////////////
    const downloadBtn = document.getElementById("download-word-btn");

    downloadBtn.addEventListener("click", async () => {
        // Блокируем кнопку
        downloadBtn.disabled = true;
        downloadBtn.innerHTML = `<span>Генерация...</span>
        <svg class="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path>
        </svg>`;

        try {
            const editorData = await editor.save();
            const formData = new FormData(form);
            formData.delete("files");

            formData.set("technical_text", JSON.stringify(editorData));

            // Добавим время заполнения формы
            const elapsed = Date.now() - startTime;
            formData.append("form_time", elapsed);

            // Получим reCAPTCHA токен
            const token = await new Promise((resolve, reject) => {
                grecaptcha.ready(() => {
                    grecaptcha.execute(siteKey, { action: "download_word" }).then(resolve).catch(reject);
                });
            });

            formData.append("g_recaptcha_response", token);

            const response = await fetch("/generate-word", {
                method: "POST",
                body: formData,
            });

            const contentType = response.headers.get("content-type") || "";

            if (response.ok && contentType.includes("application/vnd.openxmlformats-officedocument.wordprocessingml.document")) {
                // Получен файл .docx — создаем ссылку и скачиваем
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement("a");
                a.href = url;
                a.download = "ТехническоеЗадание.docx";
                document.body.appendChild(a);
                a.click();
                a.remove();
                window.URL.revokeObjectURL(url);
            } else {
                // Возможно пришел JSON с ошибкой
                let json = {};
                try {
                    json = await response.json();
                } catch (_) { }

                window.dispatchEvent(new CustomEvent("toast", {
                    detail: {
                        message: (json?.status === "error" ? json.message : null) || "Не удалось сгенерировать документ.",
                        type: "error"
                    }
                }));
            }

        } catch (error) {
            console.error("Ошибка при отправке формы:", error);
            window.dispatchEvent(new CustomEvent("toast", {
                detail: {
                    message: "Ошибка при генерации документа.",
                    type: "error"
                }
            }));
        } finally {
            downloadBtn.disabled = false;
            downloadBtn.innerHTML = `<span>Скачать Word</span>`;
        }
    });

});