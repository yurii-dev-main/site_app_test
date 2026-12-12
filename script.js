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
  
    const QUESTS = [
      {
        title: "Загублений артефакт",
        description: "Знайди стародавній артефакт, захований у лісі.",
        reward: "Отримай 50 золотих"
      },
      {
        title: "Допомога мандрівнику",
        description: "Знайди мандрівника біля дороги та допоможи йому дістатися міста.",
        reward: "Отримай 30 золотих і зілля здоров'я"
      },
      {
        title: "Таємниця старої вежі",
        description: "Досліди стару вежу та розгадай загадку на її верхньому поверсі.",
        reward: "Отримай 40 золотих"
      },
      {
        title: "Лісові припаси",
        description: "Збери п'ять цілющих трав на галявині.",
        reward: "Отримай 20 золотих і зілля здоров'я"
      }
    ];

    const HELP_TEXT_ITEMS = [
      "/start — познайомитися з провідником",
      "/help — показати цю довідку",
      "/quest — отримати випадковий квест",
      "/media_gide — рекомендації роботи з медіа",
      "/inventory або /bag — перевірити наплічник",
      "Або просто напиши мені будь-яке повідомлення!"
    ];
  
    // 3. Знаходимо елементи HTML
    const greetingTextEl = document.getElementById("greeting-text");
    const guideReplyEl = document.getElementById("guide-reply");
    const guideReplyBtn = document.getElementById("guide-reply-button");
  
    const questResultEl = document.getElementById("quest-result");
    const questBtn = document.getElementById("quest-button");
    const sendQuestBtn = document.getElementById("send-quest-button");
    let currentTask = null;

    const inventoryListEl = document.getElementById("inventory-list");
    const inventoryBtn = document.getElementById("inventory-button");
  
    const helpListEl = document.getElementById("help-list");
    const helpBtn = document.getElementById("help-button");

    const sendCurrentTask = () => {
      if (currentTask) {
        tg?.sendData(JSON.stringify({ type: "quest", task: currentTask }));
      }
    };

    if (tg?.MainButton) {
      tg.MainButton.onClick(sendCurrentTask);
    }

    if (sendQuestBtn) {
      sendQuestBtn.addEventListener("click", sendCurrentTask);
    }
  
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
  
    if (questBtn && questResultEl) {
      let previousQuestIndex = -1;

      questBtn.addEventListener("click", () => {
        const availableQuestIndexes = QUESTS
          .map((_, index) => index)
          .filter((index) => index !== previousQuestIndex);
        const questIndex = availableQuestIndexes[
          Math.floor(Math.random() * availableQuestIndexes.length)
        ];
        previousQuestIndex = questIndex;

        const quest = QUESTS[questIndex];
        currentTask = quest;
        if (sendQuestBtn) {
          sendQuestBtn.disabled = false;
        }
        questResultEl.innerHTML = `
          <h3>${quest.title}</h3>
          <p>${quest.description}</p>
          <p><strong>Нагорода:</strong> ${quest.reward}</p>
        `;
        tg?.MainButton?.setText("Надіслати завдання в чат 🚀");
        tg?.MainButton?.show();
        tg?.HapticFeedback?.notificationOccurred("success");
      });
    }

    // 6. Логіка handle_help для наплічника (/inventory, /bag)
    if (inventoryBtn && inventoryListEl) {
      inventoryBtn.addEventListener("click", () => {
        const items = ["🎒 Мапа квесту", "Ключ від брами", "📜 Довідка провідника"];
        inventoryListEl.innerHTML = items.map((item) => `<li>${item}</li>`).join("");
        tg?.sendData(JSON.stringify({ type: "inventory", items }));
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