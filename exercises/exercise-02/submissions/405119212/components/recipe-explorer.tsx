"use client";

import { useMemo, useState } from "react";
import { recipes } from "@/lib/recipes";
import type { Recipe, RecipeCategory } from "@/types/recipe";

const categories: { label: RecipeCategory; icon: string }[] = [
  { label: "همه", icon: "✦" },
  { label: "غذای اصلی", icon: "🍽️" },
  { label: "صبحانه", icon: "☀️" },
  { label: "سالاد", icon: "🥬" },
  { label: "دسر", icon: "🍰" },
];

function RecipeCard({ recipe, index }: { recipe: Recipe; index: number }) {
  const [saved, setSaved] = useState(false);

  return (
    <article className="recipe-card" style={{ animationDelay: `${index * 55}ms` }}>
      <div className={`recipe-art ${recipe.tone}`}>
        {recipe.featured && <span className="popular-badge">محبوب</span>}
        <button
          className={`save-button ${saved ? "saved" : ""}`}
          type="button"
          aria-label={saved ? "حذف از علاقه‌مندی‌ها" : "افزودن به علاقه‌مندی‌ها"}
          aria-pressed={saved}
          onClick={() => setSaved(!saved)}
        >
          {saved ? "♥" : "♡"}
        </button>
        <span className="food-emoji" aria-hidden="true">{recipe.emoji}</span>
        <span className="art-sparkle sparkle-one">✳</span>
        <span className="art-sparkle sparkle-two">✦</span>
      </div>
      <div className="recipe-copy">
        <div className="recipe-meta">
          <span className="category-label">{recipe.category}</span>
          <span className="rating"><span>★</span> {recipe.rating}</span>
        </div>
        <h3>{recipe.title}</h3>
        <p>{recipe.description}</p>
        <div className="recipe-footer">
          <span><span className="meta-icon">◷</span> {recipe.time} دقیقه</span>
          <span className="difficulty">{recipe.difficulty}</span>
        </div>
      </div>
    </article>
  );
}

export function RecipeExplorer() {
  const [query, setQuery] = useState("");
  const [activeCategory, setActiveCategory] = useState<RecipeCategory>("همه");

  const filteredRecipes = useMemo(() => {
    const normalizedQuery = query.trim().toLocaleLowerCase("fa");
    return recipes.filter((recipe) => {
      const matchesCategory = activeCategory === "همه" || recipe.category === activeCategory;
      const searchableText = [recipe.title, recipe.description, ...recipe.ingredients]
        .join(" ")
        .toLocaleLowerCase("fa");
      return matchesCategory && searchableText.includes(normalizedQuery);
    });
  }, [activeCategory, query]);

  return (
    <main className="page-shell">
      <header className="topbar">
        <a className="brand" href="#home" aria-label="خوشمزه، صفحه اصلی">
          <span className="brand-mark">خ</span>
          <span>خوشمزه<span className="brand-dot">.</span></span>
        </a>
        <nav className="top-links" aria-label="ناوبری اصلی">
          <a className="top-link active" href="#recipes">دستورها</a>
          <a className="top-link" href="#categories">دسته‌بندی‌ها</a>
          <a className="top-link" href="#about">درباره ما</a>
        </nav>
        <a className="share-button" href="#recipes"><span>＋</span> کشف دستورها</a>
      </header>

      <section className="hero" id="home">
        <div className="hero-copy">
          <div className="eyebrow"><span className="eyebrow-line" /> الهام روزانه برای آشپزی <span>✦</span></div>
          <h1>امروز چی<br /><span>خوشمزه</span> بپزیم؟</h1>
          <p>دستورهای ساده و دوست‌داشتنی برای لحظه‌هایی که<br className="desktop-break" /> دلت یک غذای خانگی خوش‌عطر می‌خواهد.</p>
          <a className="hero-cta" href="#recipes">بریم سراغ دستورها <span>←</span></a>
          <div className="hero-note"><span className="note-avatars"><i>🍅</i><i>🥑</i><i>🍋</i></span><span>با مواد ساده، یک چیز خوشمزه بساز!</span></div>
        </div>
        <div className="hero-visual" aria-label="تصویر تزئینی غذای خانگی">
          <div className="hero-circle circle-back" />
          <div className="hero-food">🍝</div>
          <div className="hero-leaf leaf-a">✿</div>
          <div className="hero-leaf leaf-b">✦</div>
          <div className="floating-note"><span>♡</span><div><strong>با عشق بپز</strong><small>هر روز یک تجربه تازه</small></div></div>
          <div className="floating-time"><span>◷</span> آماده در ۳۰ دقیقه</div>
        </div>
        <div className="hero-stamp"><span>FRESH</span><b>✳</b><span>DAILY</span></div>
      </section>

      <section className="recipes-section" id="recipes">
        <div className="section-heading">
          <div>
            <div className="section-kicker">انتخاب خوشمزه‌ی امروز <span>✦</span></div>
            <h2>یه چیزی برای <span>چشیدن</span></h2>
          </div>
          <p>از یک صبحانه‌ی سبک تا شام دلچسب،<br /> انتخاب با توست.</p>
        </div>

        <div className="explore-controls" id="categories">
          <div className="category-list" role="group" aria-label="فیلتر بر اساس دسته‌بندی">
            {categories.map((category) => (
              <button
                className={`category-button ${activeCategory === category.label ? "selected" : ""}`}
                key={category.label}
                type="button"
                aria-pressed={activeCategory === category.label}
                onClick={() => setActiveCategory(category.label)}
              >
                <span>{category.icon}</span>{category.label}
              </button>
            ))}
          </div>
          <label className="search-box">
            <span className="search-icon" aria-hidden="true">⌕</span>
            <input
              type="search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="چی دلت می‌خواد؟"
              aria-label="جست‌وجوی غذا یا مواد اولیه"
            />
            <kbd>⌘ K</kbd>
          </label>
        </div>

        <div className="results-line" aria-live="polite">
          <span>{query || activeCategory !== "همه" ? "نتیجه‌های جست‌وجو" : "دستورهای دوست‌داشتنی"}</span>
          <span>{filteredRecipes.length} دستور</span>
        </div>

        {filteredRecipes.length > 0 ? (
          <div className="recipe-grid">
            {filteredRecipes.map((recipe, index) => <RecipeCard key={recipe.id} recipe={recipe} index={index} />)}
          </div>
        ) : (
          <div className="empty-state">
            <span>🥄</span>
            <h3>چیزی پیدا نشد!</h3>
            <p>نام غذا یا ماده‌ی اولیه‌ی دیگری را امتحان کن.</p>
            <button type="button" onClick={() => { setQuery(""); setActiveCategory("همه"); }}>نمایش همه دستورها</button>
          </div>
        )}
      </section>

      <footer className="footer" id="about">
        <a className="brand footer-brand" href="#home"><span className="brand-mark">خ</span><span>خوشمزه<span className="brand-dot">.</span></span></a>
        <span>با عشق پخته شده <span className="footer-heart">♥</span></span>
        <span>دستورهای ساده برای روزهای خوشمزه</span>
      </footer>
    </main>
  );
}
