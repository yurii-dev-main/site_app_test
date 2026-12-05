document.addEventListener("DOMContentLoaded", () => {
    // 1. Інтеграція з Telegram WebApp SDK (якщо додаток відкрито в Telegram)
    const tg = window.Telegram?.WebApp;
    if (tg) {
      tg.ready();
      tg.expand();
    }
  
    // 2. Дані бота з bot.py
    const GUIDE_REPLIES = [
      "Привіт",
      "Скоро початок завдання, готуйся",
      "Ще не знаю що сказати",
      "Ти все зможеш"
    ];
  
    const HELP_TEXT_ITEMS = [
      "/start — познайомитися з провідником",
      "/help — показати цю довідку",
      "/media_gide — рекомендації роботи з медіа",
      "/inventory або /bag — перевірити наплічник",
      "Або просто напиши мені будь-яке повідомлення!"
    ];
  
    // 3. Знаходимо елементи HTML
    const greetingTextEl = document.getElementById("greeting-text");
    const guideReplyEl = document.getElementById("guide-reply");
    const guideReplyBtn = document.getElementById("guide-reply-button");
  
    const inventoryListEl = document.getElementById("inventory-list");
    const inventoryBtn = document.getElementById("inventory-button");
  
    const helpListEl = document.getElementById("help-list");
    const helpBtn = document.getElementById("help-button");
  
    // 4. Логіка /start: Підставляємо ім'я користувача (з Telegram або за замовчуванням)
    const userName = tg?.initDataUnsafe?.user?.first_name || "Mандрівнику";
    if (greetingTextEl) {
      greetingTextEl.textContent = `Вітаю у світі пригод, ${userName}! 🗺️ Я твій особистий провідник у цьому квесті. Натисни кнопки нижче, щоб дізнатися мої можливості.`;
    }
  
    // 5. Логіка handle_any_message: Випадкова репліка провідника
    if (guideReplyBtn && guideReplyEl) {
      guideReplyBtn.addEventListener("click", () => {
        const randomIndex = Math.floor(Math.random() * GUIDE_REPLIES.length);
        const randomReply = GUIDE_REPLIES[randomIndex];
        guideReplyEl.textContent = randomReply;
        
        // Вібро-відгук у Telegram при кліку (за наявності)
        tg?.HapticFeedback?.impactOccurred("light");
      });
    }
  
    // 6. Логіка handle_help для наплічника (/inventory, /bag)
    if (inventoryBtn && inventoryListEl) {
      inventoryBtn.addEventListener("click", () => {
        inventoryListEl.innerHTML = `
          <li>🎒 Мапа квесту</li>
          <li>Ключ від брами</li>
          <li>📜 Довідка провідника</li>
        `;
        tg?.HapticFeedback?.notificationOccurred("success");
      });
    }
  
    // 7. Логіка handle_help для довідки (/help)
    if (helpBtn && helpListEl) {
      helpBtn.addEventListener("click", () => {
        helpListEl.innerHTML = "";
        HELP_TEXT_ITEMS.forEach((item) => {
          const li = document.createElement("li");
          li.textContent = item;
          helpListEl.appendChild(li);
        });
        tg?.HapticFeedback?.impactOccurred("medium");
      });
    }
  });