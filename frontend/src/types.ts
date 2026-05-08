export interface Ingredient {
  item: string;
  amount: string;
}

export interface Drink {
  name: string;
  base: "coffee" | "matcha";
  description: string;
  ingredients: Ingredient[];
  steps: string[];
  flavour_profile: string[];
  best_served: "hot" | "iced" | "both";
}
