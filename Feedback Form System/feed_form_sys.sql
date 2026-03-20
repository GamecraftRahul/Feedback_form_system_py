-- --------------------------------------------
-- CREATE DATABASE
-- --------------------------------------------
CREATE DATABASE IF NOT EXISTS feedback_system
CHARACTER SET utf8mb4
COLLATE utf8mb4_general_ci;
USE feedback_system;

-- --------------------------------------------
-- TABLE: users (people who submit feedback or admins)
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(150) UNIQUE,
    phone VARCHAR(30),
    role ENUM('respondent','admin') DEFAULT 'respondent',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- --------------------------------------------
-- TABLE: forms (each feedback form)
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS forms (
    form_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- --------------------------------------------
-- TABLE: questions (questions per form)
-- q_type: text, rating (numeric), choice (multiple choice single answer)
-- choices: JSON/text list for choice-type questions (comma-separated)
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS questions (
    question_id INT AUTO_INCREMENT PRIMARY KEY,
    form_id INT NOT NULL,
    question_text TEXT NOT NULL,
    q_type ENUM('text','rating','choice') NOT NULL DEFAULT 'text',
    choices TEXT DEFAULT NULL,
    seq INT DEFAULT 0,
    FOREIGN KEY (form_id) REFERENCES forms(form_id) ON DELETE CASCADE
);

-- --------------------------------------------
-- TABLE: responses (one row per form submission)
-- user_id nullable: anonymous submissions allowed
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS responses (
    response_id INT AUTO_INCREMENT PRIMARY KEY,
    form_id INT NOT NULL,
    user_id INT DEFAULT NULL,
    submitted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (form_id) REFERENCES forms(form_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
);

-- --------------------------------------------
-- TABLE: answers (stores each answer for a response)
-- rating stored in answer_text for simplicity; numeric rating in rating_value
-- --------------------------------------------
CREATE TABLE IF NOT EXISTS answers (
    answer_id INT AUTO_INCREMENT PRIMARY KEY,
    response_id INT NOT NULL,
    question_id INT NOT NULL,
    answer_text TEXT,
    rating_value INT, -- for q_type='rating' (e.g. 1-5)
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (response_id) REFERENCES responses(response_id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(question_id) ON DELETE CASCADE
);

-- --------------------------------------------
-- SAMPLE DATA: users
-- --------------------------------------------
INSERT INTO users (full_name, email, phone, role) VALUES
('Rahul Patil', 'rahul@example.com', '9876543210', 'admin'),
('Sneha More', 'sneha@example.com', '9988774455', 'respondent'),
('Amit Deshmukh', 'amit@example.com', '9123456789', 'respondent');

-- --------------------------------------------
-- SAMPLE DATA: forms
-- --------------------------------------------
INSERT INTO forms (title, description, is_active) VALUES
('Conference Feedback - 2025', 'Post-event feedback for the annual tech conference.', 1),
('Product Support Feedback', 'Feedback form for after-support-review.', 1);

-- --------------------------------------------
-- SAMPLE DATA: questions for "Conference Feedback - 2025" (form_id = 1)
-- --------------------------------------------
INSERT INTO questions (form_id, question_text, q_type, choices, seq) VALUES
(1, 'How would you rate the overall event?', 'rating', NULL, 1),
(1, 'Which sessions did you find most useful? (comma separated)', 'text', NULL, 2),
(1, 'How satisfied were you with venue arrangements?', 'rating', NULL, 3),
(1, 'Would you recommend this event to a friend?', 'choice', 'Yes,No,Maybe', 4),
(1, 'Any additional comments or suggestions?', 'text', NULL, 5);

-- --------------------------------------------
-- SAMPLE DATA: questions for "Product Support Feedback" (form_id = 2)
-- --------------------------------------------
INSERT INTO questions (form_id, question_text, q_type, choices, seq) VALUES
(2, 'Rate your support experience (1-5)', 'rating', NULL, 1),
(2, 'Was your issue resolved?', 'choice', 'Yes,Partially,No', 2),
(2, 'Comments about the support agent', 'text', NULL, 3);

-- --------------------------------------------
-- SAMPLE SUBMISSIONS: responses + answers
-- --------------------------------------------
-- Rahul (admin) submits a sample response to form_id=1
INSERT INTO responses (form_id, user_id) VALUES (1, 1);
SET @last_response_id = LAST_INSERT_ID();

INSERT INTO answers (response_id, question_id, rating_value, answer_text) VALUES
(@last_response_id, 1, 5, NULL), -- overall rating = 5
(@last_response_id, 2, NULL, 'Keynote, Cloud Security'), -- useful sessions
(@last_response_id, 3, 4, NULL), -- venue rating = 4
(@last_response_id, 4, NULL, 'Yes'), -- choice
(@last_response_id, 5, NULL, 'Great event. More networking time would help.');

-- Sneha (respondent) anonymous-like submission to form_id=1
INSERT INTO responses (form_id, user_id) VALUES (1, 2);
SET @last_response_id = LAST_INSERT_ID();

INSERT INTO answers (response_id, question_id, rating_value, answer_text) VALUES
(@last_response_id, 1, 4, NULL),
(@last_response_id, 2, NULL, 'AI Workshop, ML Lab'),
(@last_response_id, 3, 3, NULL),
(@last_response_id, 4, NULL, 'Maybe'),
(@last_response_id, 5, NULL, 'Good speakers but AV had issues.');

-- Sample response to form_id=2 (Product Support Feedback)
INSERT INTO responses (form_id, user_id) VALUES (2, 3);
SET @last_response_id = LAST_INSERT_ID();

INSERT INTO answers (response_id, question_id, rating_value, answer_text) VALUES
(@last_response_id, (SELECT question_id FROM questions WHERE form_id=2 AND seq=1), 5, NULL),
(@last_response_id, (SELECT question_id FROM questions WHERE form_id=2 AND seq=2), NULL, 'Yes'),
(@last_response_id, (SELECT question_id FROM questions WHERE form_id=2 AND seq=3), NULL, 'Agent was helpful and polite.');

-- --------------------------------------------
-- QUICK INDEXES (optional, for performance)
-- --------------------------------------------
CREATE INDEX idx_forms_active ON forms(is_active);
CREATE INDEX idx_questions_form ON questions(form_id);
CREATE INDEX idx_responses_form ON responses(form_id);
CREATE INDEX idx_answers_response ON answers(response_id);

-- Done.
