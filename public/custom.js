if (!window.isSecureContext) {
    // 先确保 clipboard 对象存在
    if (!navigator.clipboard) {
        navigator.clipboard = {};
    }

    // 补充缺失的 ClipboardItem 类
    if (typeof ClipboardItem === 'undefined') {
        window.ClipboardItem = class ClipboardItem {
            constructor(data) {
                this.data = data;
            }
        };
    }

    // 覆盖 clipboard.write（Chainlit 复制代码块走这里）
    navigator.clipboard.write = async (items) => {
        for (const item of items) {
            for (const [type, blobPromise] of Object.entries(item.data)) {
                if (type === 'text/plain') {
                    const blob = await blobPromise;
                    const text = await blob.text();
                    const el = document.createElement('textarea');
                    el.value = text;
                    el.style.position = 'fixed';
                    el.style.opacity = '0';
                    document.body.appendChild(el);
                    el.select();
                    document.execCommand('copy');
                    document.body.removeChild(el);
                    return;
                }
            }
        }
    };

    // 覆盖 clipboard.writeText（普通文本复制走这里）
    navigator.clipboard.writeText = (text) => {
        return new Promise((resolve, reject) => {
            const el = document.createElement('textarea');
            el.value = text;
            el.style.position = 'fixed';
            el.style.opacity = '0';
            document.body.appendChild(el);
            el.select();
            const ok = document.execCommand('copy');
            document.body.removeChild(el);
            ok ? resolve() : reject(new Error('copy failed'));
        });
    };
}
