// Sample data shaped exactly like the backend responses in docs/API.md.
// Used by mock mode and by tests. Quiz answer keys live here only for the
// mock "server"; the UI never receives them before a quiz is submitted.

export const DEMO_EMAIL = "student@example.com";
export const DEMO_PASSWORD = "password123";

export const sampleMaterials = {
  summary:
    "Relational databases store data in tables made of rows and columns. Each table has a primary key " +
    "that uniquely identifies a row, and foreign keys link rows in one table to rows in another. " +
    "Normalization organizes tables to reduce duplicated data: first normal form removes repeating groups, " +
    "second normal form removes partial dependencies on a composite key, and third normal form removes " +
    "transitive dependencies. SQL is the standard language for defining, querying and changing relational data. " +
    "Transactions group several operations so they either all succeed or all fail, following the ACID " +
    "properties: atomicity, consistency, isolation and durability.",
  flashcards: [
    { question: "What does a primary key do?", answer: "It uniquely identifies each row in a table." },
    { question: "What is a foreign key?", answer: "A column that references the primary key of another table." },
    { question: "What does first normal form (1NF) require?", answer: "Atomic values and no repeating groups." },
    { question: "What does ACID stand for?", answer: "Atomicity, Consistency, Isolation, Durability." },
    { question: "What is a transaction?", answer: "A group of operations that succeed or fail as a single unit." },
  ],
  quiz_questions: [
    {
      question: "Which key uniquely identifies a row in a table?",
      options: ["Foreign key", "Primary key", "Index key", "Sort key"],
      correct_option_index: 1,
      explanation: "A primary key must be unique and not null, so it identifies exactly one row.",
    },
    {
      question: "Which normal form removes transitive dependencies?",
      options: ["First normal form", "Second normal form", "Third normal form", "Boyce-Codd only"],
      correct_option_index: 2,
      explanation: "Third normal form requires non-key columns to depend only on the key, not on other non-key columns.",
    },
    {
      question: "In ACID, what does 'atomicity' guarantee?",
      options: [
        "Data is encrypted at rest",
        "All operations in a transaction succeed or none do",
        "Transactions run one at a time",
        "Saved data survives a crash",
      ],
      correct_option_index: 1,
      explanation: "Atomicity means a transaction is all-or-nothing. Surviving a crash is durability.",
    },
    {
      question: "Which language is the standard for querying relational databases?",
      options: ["HTML", "Python", "SQL", "JSON"],
      correct_option_index: 2,
      explanation: "SQL (Structured Query Language) is the standard language for relational databases.",
    },
  ],
};
