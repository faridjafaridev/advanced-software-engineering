export type RecipeCategory = "همه" | "غذای اصلی" | "صبحانه" | "سالاد" | "دسر";

export type Recipe = {
  id: number;
  title: string;
  description: string;
  category: Exclude<RecipeCategory, "همه">;
  time: number;
  difficulty: "آسان" | "متوسط";
  rating: string;
  emoji: string;
  tone: string;
  ingredients: string[];
  featured?: boolean;
};
