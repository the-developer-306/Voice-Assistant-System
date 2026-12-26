-- JAARVIS 2.0 database setup
-- Run this script in MySQL if the database and contacts table are not already present.
--
-- Existing projects used:
--   contacts(NAME, SURNAME, MOBILE_NUMBER, bio)
--
-- CONTACT_ID is added as a primary key so UPDATE and DELETE can change
-- exactly one record. The original four columns are kept unchanged.

CREATE DATABASE IF NOT EXISTS datatank;
USE datatank;

CREATE TABLE IF NOT EXISTS contacts (
    CONTACT_ID INT AUTO_INCREMENT PRIMARY KEY,
    NAME VARCHAR(100) NOT NULL,
    SURNAME VARCHAR(100) NOT NULL,
    MOBILE_NUMBER VARCHAR(20) NOT NULL,
    bio VARCHAR(255)
);
