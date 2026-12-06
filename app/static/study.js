// Flashcard session: show front, reveal back, grade with SM-2 buttons. "again" puts the card back at the end.
(function () {
  const cards = JSON.parse(document.getElementById("cards-data").textContent);
  const $ = (id) => document.getElementById(id);
  let i = 0;
  let total = cards.length;

  function speak(card) {
    if (card.audio_url) { new Audio(card.audio_url).play().catch(() => tts(card.headword)); }
    else { tts(card.headword); }
  }
  function tts(text) {
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "en-GB";
    speechSynthesis.speak(u);
  }
  function render() {
    if (i >= cards.length) {
      ["card", "show-row", "grade-row", "progress"].forEach((id) => ($(id).hidden = true));
      $("done").hidden = false;
      return;
    }
    const c = cards[i];
    $("progress").textContent = `Thẻ ${Math.min(i + 1, total)} / ${total}`;
    $("tag").textContent = c.is_new ? "Từ mới" : "Ôn tập";
    $("hw").textContent = c.headword;
    $("ipa").textContent = c.ipa || "";
    $("vi").textContent = c.meaning_vi || "";
    $("meanings").innerHTML = "";
    (c.meanings || []).forEach((m) => {
      const li = document.createElement("li");
      li.innerHTML = `<i></i> <span></span>${m.example ? "<div class='ex'></div>" : ""}`;
      li.querySelector("i").textContent = m.pos;
      li.querySelector("span").textContent = m.definition;
      if (m.example) li.querySelector(".ex").textContent = "“" + m.example + "”";
      $("meanings").appendChild(li);
    });
    if (!c.meanings || !c.meanings.length) $("meanings").innerHTML = "<li class='muted'>Chưa có nghĩa (từ điển chưa tải).</li>";
    $("syn").textContent = c.synonyms && c.synonyms.length ? "Đồng nghĩa: " + c.synonyms.join(", ") : "";
    $("back").hidden = true;
    $("show-row").hidden = false;
    $("grade-row").hidden = true;
  }
  function reveal() {
    $("back").hidden = false;
    $("show-row").hidden = true;
    $("grade-row").hidden = false;
    speak(cards[i]);
  }
  async function grade(answer) {
    const c = cards[i];
    const r = await fetch("/api/review", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ word_id: c.word_id, answer }),
    });
    if (!r.ok) { alert("Lưu thất bại: " + r.status); return; }
    if (answer === "again") { cards.push(Object.assign({}, c, { is_new: false })); total++; }
    i++;
    render();
  }
  $("show").onclick = reveal;
  $("speak").onclick = () => speak(cards[i]);
  document.querySelectorAll("[data-a]").forEach((b) => (b.onclick = () => grade(b.dataset.a)));
  document.addEventListener("keydown", (e) => {
    if (i >= cards.length) return;
    if (e.code === "Space" && !$("show-row").hidden) { e.preventDefault(); reveal(); }
    const map = { Digit1: "again", Digit2: "hard", Digit3: "good", Digit4: "easy" };
    if (map[e.code] && !$("grade-row").hidden) grade(map[e.code]);
  });
  render();
})();
