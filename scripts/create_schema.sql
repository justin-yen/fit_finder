-- Fit Finder Database Schema
-- Run this script in Supabase SQL Editor to create all tables

-- Enable UUID extension (usually already enabled in Supabase)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create enum types
CREATE TYPE search_status AS ENUM ('pending', 'processing', 'completed', 'failed');
CREATE TYPE match_source AS ENUM ('google_lens', 'bing');

-- Create outfit_searches table
CREATE TABLE outfit_searches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    original_image_url VARCHAR(2048) NOT NULL,
    status search_status NOT NULL DEFAULT 'pending',
    gemini_analysis JSONB,
    total_items_found INTEGER NOT NULL DEFAULT 0,
    error_message TEXT,
    searched_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Create clothing_items table
CREATE TABLE clothing_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    search_id UUID NOT NULL REFERENCES outfit_searches(id) ON DELETE CASCADE,
    category VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    color JSONB,
    material VARCHAR(100),
    style JSONB,
    position INTEGER NOT NULL DEFAULT 0,
    cropped_image_url VARCHAR(2048),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Create product_matches table
CREATE TABLE product_matches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    clothing_item_id UUID NOT NULL REFERENCES clothing_items(id) ON DELETE CASCADE,
    product_name VARCHAR(500) NOT NULL,
    brand VARCHAR(200),
    price VARCHAR(50),
    product_url TEXT NOT NULL,
    product_image_url TEXT,
    retailer VARCHAR(200),
    match_type VARCHAR(50),
    confidence_score DOUBLE PRECISION,
    source match_source NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Create indexes for foreign keys and common queries
CREATE INDEX idx_clothing_items_search_id ON clothing_items(search_id);
CREATE INDEX idx_product_matches_clothing_item_id ON product_matches(clothing_item_id);
CREATE INDEX idx_outfit_searches_status ON outfit_searches(status);
CREATE INDEX idx_outfit_searches_created_at ON outfit_searches(created_at DESC);

-- Create function to auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create triggers for auto-updating updated_at
CREATE TRIGGER update_outfit_searches_updated_at
    BEFORE UPDATE ON outfit_searches
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_clothing_items_updated_at
    BEFORE UPDATE ON clothing_items
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_product_matches_updated_at
    BEFORE UPDATE ON product_matches
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Grant permissions (Supabase uses authenticated and anon roles)
-- Uncomment and adjust these if you need RLS (Row Level Security)
-- ALTER TABLE outfit_searches ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE clothing_items ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE product_matches ENABLE ROW LEVEL SECURITY;
