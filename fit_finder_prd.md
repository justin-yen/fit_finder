# Product Requirements Document
## Outfit Recognition & Shopping App

---

**Version:** 1.0  
**Date:** February 2026  
**Platform:** iOS (iPhone & iPad)  
**Status:** Draft - Pre-Development

---

## 1. Executive Summary

This document outlines the requirements for an iOS mobile application that enables users to identify and purchase clothing items from outfit images. The app leverages AI-powered visual recognition and reverse image search technology to break down outfits into individual pieces and provide direct shopping links to purchase each item.

### 1.1 Core Value Proposition

Users can photograph or upload any outfit they admire and immediately find where to buy each piece of clothing, eliminating the frustration of seeing an outfit they love but not knowing where to shop for it.

### 1.2 Target Users

- Fashion-conscious consumers who follow trends on social media
- Online shoppers looking for specific clothing items they've seen in photos
- Users who want to recreate celebrity or influencer looks
- Anyone seeking style inspiration with immediate shopping options

---

## 2. Product Overview

### 2.1 Product Description

An iOS mobile application that combines computer vision, artificial intelligence, and e-commerce integration to identify clothing items from images and provide direct purchase links. The app uses Google Gemini API for outfit analysis and multiple reverse image search APIs to find exact or similar products available for purchase online.

### 2.2 Key Features

- **Image Upload & Analysis** - Upload screenshots or photos of outfits for AI-powered breakdown
- **Outfit Dissection** - Automatic identification and categorization of individual clothing items
- **Product Matching** - Reverse image search to find exact or similar items with purchase links
- **In-App Browser** - Seamless purchasing experience without leaving the app
- **Search History** - Automatic saving of all searches with images and results
- **Wishlist Management** - Save favorite items across multiple wishlists
- **User Profiles** - Personalized experience with fashion category preferences

---

## 3. Technical Architecture

### 3.1 Technology Stack

#### Frontend (iOS App)

- **Language:** Swift
- **UI Framework:** SwiftUI
- **Camera Integration:** AVFoundation / UIImagePickerController
- **In-App Browser:** WKWebView
- **Local Storage:** Core Data or SwiftData
- **Minimum iOS Version:** iOS 16.0+

#### Backend Services

- **API Server:** Node.js or Python (FastAPI/Flask)
- **Authentication:** Firebase Auth or custom JWT implementation
- **Database:** PostgreSQL (primary) with JSONB support
- **Cloud Storage:** Firebase Storage, AWS S3, or Google Cloud Storage
- **Hosting:** AWS, Google Cloud Platform, or Heroku

#### Third-Party APIs

- **Google Gemini API (Gemini Vision)** - Primary AI for outfit analysis and item identification
- **Google Lens API (via SerpAPI)** - Primary reverse image search for exact product matching
- **Bing Visual Search API** - Secondary reverse image search
- **Pinterest Visual Search API** - Tertiary search, particularly for fashion items
- **Google Vision API Product Search** - Optional for catalog-based matching

### 3.2 System Architecture Flow

**Image Processing Pipeline:**

1. User uploads image via iOS app
2. Image is uploaded to cloud storage and URL is generated
3. Backend sends image to Gemini Vision API for outfit analysis
4. Gemini identifies individual clothing items with descriptions and categories
5. For each identified item, parallel reverse image searches are executed across multiple APIs
6. Results are aggregated, ranked by confidence score and availability
7. Product matches are stored in database with metadata
8. Results are returned to iOS app for display
9. Search history is automatically saved to user account

---

## 4. Data Models

The application uses a relational database structure (PostgreSQL) with the following core entities:

### 4.1 User

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| email | String | Unique, required |
| username | String | Unique, optional |
| passwordHash | String | Encrypted password |
| profileImageUrl | String | Cloud storage URL |
| createdAt | Timestamp | Account creation |
| updatedAt | Timestamp | Last update |
| fashionCategories | Array<String> | User preferences (e.g., ["streetwear", "vintage", "minimalist"]) |
| preferredBrands | Array<String> | Optional brand preferences |
| budgetRange | Object | { min: Number, max: Number } |

### 4.2 OutfitSearch

Represents a single search session where a user uploads an outfit image.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| userId | UUID | Foreign key → User |
| originalImageUrl | String | Cloud storage URL |
| thumbnailUrl | String | Optional, for faster loading |
| searchedAt | Timestamp | Search timestamp |
| status | Enum | "processing", "completed", "failed" |
| geminiAnalysis | JSON | { rawResponse, identifiedItems, overallStyle, confidence } |
| totalItemsFound | Number | Count of items identified |
| searchDurationMs | Number | Optional, for analytics |

### 4.3 ClothingItem

Individual clothing pieces identified within an outfit.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| searchId | UUID | Foreign key → OutfitSearch |
| category | Enum | "jacket", "top", "bottom", "shoes", "accessory", "bag", "other" |
| description | String | "Black leather bomber jacket" |
| aiGeneratedDescription | Text | Full Gemini description |
| croppedImageUrl | String | Optional - extracted item from outfit |
| boundingBox | JSON | Optional - { x, y, width, height } |
| color | Array<String> | ["black", "silver accents"] |
| material | String | Optional - "leather" |
| brand | String | Optional - if identifiable |
| style | Array<String> | ["casual", "edgy"] |
| position | Number | Order in the outfit (1, 2, 3...) |
| createdAt | Timestamp | When identified |

### 4.4 ProductMatch

Shopping results for each identified clothing item.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| clothingItemId | UUID | Foreign key → ClothingItem |
| productName | String | Product title |
| brand | String | Optional brand |
| price | Decimal | Product price |
| currency | String | "USD" |
| productUrl | String | Direct purchase link |
| productImageUrl | String | Product image |
| retailer | String | "Zara", "ASOS", etc. |
| matchType | Enum | "exact", "high_confidence", "similar" |
| confidenceScore | Decimal | 0.0 - 1.0 |
| source | String | "google_lens", "vision_api", "bing" |
| inStock | Boolean | Availability |
| sizes | Array<String> | Optional available sizes |
| foundAt | Timestamp | When match was found |
| lastCheckedAt | Timestamp | For availability updates |

### 4.5 Wishlist

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| userId | UUID | Foreign key → User |
| name | String | "Summer Fits", "Work Wardrobe" |
| description | String | Optional description |
| isDefault | Boolean | One default wishlist per user |
| createdAt | Timestamp | When created |
| updatedAt | Timestamp | Last modified |

### 4.6 WishlistItem

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| wishlistId | UUID | Foreign key → Wishlist |
| productMatchId | UUID | Foreign key → ProductMatch (optional) |
| productName | String | Cached product name |
| productUrl | String | Cached URL |
| productImageUrl | String | Cached image |
| price | Decimal | Optional cached price |
| retailer | String | Cached retailer |
| notes | Text | Optional user notes |
| priority | Enum | "high", "medium", "low" |
| addedAt | Timestamp | When added to wishlist |
| purchasedAt | Timestamp | Optional - track if bought |

### 4.7 SavedSearch (Optional)

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| userId | UUID | Foreign key → User |
| searchId | UUID | Foreign key → OutfitSearch |
| customName | String | Optional - "Wedding outfit inspo" |
| tags | Array<String> | ["formal", "spring2024"] |
| isFavorite | Boolean | Quick access flag |
| savedAt | Timestamp | When saved |

### 4.8 Relationships Summary

```
User (1) ←→ (many) OutfitSearch
User (1) ←→ (many) Wishlist
User (1) ←→ (many) SavedSearch

OutfitSearch (1) ←→ (many) ClothingItem
ClothingItem (1) ←→ (many) ProductMatch

Wishlist (1) ←→ (many) WishlistItem
ProductMatch (1) ←→ (many) WishlistItem

SavedSearch (many) ←→ (1) OutfitSearch
```

---

## 5. Feature Requirements

### 5.1 MVP Features (Phase 1)

#### 5.1.1 Image Upload & Capture

**Requirements:**
- Users can upload existing photos from their camera roll
- Users can take new photos directly within the app
- Image preview before submission
- Basic image editing (crop, rotate) before analysis
- Support for JPG, PNG, HEIC formats
- Maximum image size: 10MB
- Image compression for optimal upload speed

#### 5.1.2 AI Outfit Analysis

**Requirements:**
- Gemini Vision API integration for image analysis
- Identification of individual clothing items in the outfit
- Categorization of items (jacket, top, bottom, shoes, accessories)
- Extraction of item attributes: color, material, style, and brand (when identifiable)
- Display loading state during analysis with estimated time
- Error handling for failed analysis with retry option
- Graceful handling of images with no detectable clothing items

#### 5.1.3 Product Matching & Search

**Requirements:**
- Integration with Google Lens API via SerpAPI as primary search engine
- Secondary integration with Bing Visual Search API
  - only use Bing if Google Lens doesn't yield any results
- Display exact matches with high confidence scores prominently
- Show similar alternatives when exact matches are unavailable
- Display product information: name, price, retailer, and product image
- Confidence score indicator for each match (exact, high confidence, similar)
- Stock availability indicator when available from API
- Minimum 3 product matches per clothing item when available
- Indicate if a match result is exact match or a similar item
- Handle cases where no matches are found with helpful messaging

#### 5.1.4 Results Display

**Requirements:**
- Display original outfit image at top of results
- Show identified clothing items in logical order (top to bottom)
- Each item displays its AI-generated description and category
- Product matches displayed as cards with images, prices, and retailer names
- Ability to expand/collapse each clothing item section
- Filter options by price range and retailer
- Sort options: price (low to high, high to low), relevance
- Clear visual distinction between exact matches and similar items

#### 5.1.5 In-App Browser

**Requirements:**
- WKWebView integration for seamless browsing
- Navigation bar with back, forward, and close buttons
- Loading indicator during page load
- Share button to open in Safari or share link
- Cookie and session handling for shopping carts
- Ability to bookmark page within app
- Support for secure checkout processes

#### 5.1.6 Search History

**Requirements:**
- Automatic saving of all searches with timestamp
- Display thumbnail of original uploaded image
- Show number of items identified in each search
- Chronological sorting (newest first)
- Tap to view full search results again
- Swipe to delete individual search history entries
- "Clear all history" option with confirmation dialog
- Local storage using Core Data for offline access
- Efficient image caching for fast loading

### 5.2 Phase 2 Features

#### 5.2.1 User Authentication & Profiles

**Requirements:**
- Email and password registration
- Social login options (Sign in with Apple, Google)
- Password reset functionality
- Email verification
- Profile picture upload
- Username selection
- Fashion category preferences selection:
  - Streetwear, Formal, Casual, Vintage, Minimalist, Athleisure, Bohemian, etc.
- Preferred brands list
- Budget range preferences (min/max price filters)
- Cloud sync of search history across devices
- Account deletion option

#### 5.2.2 Wishlist Management

**Requirements:**
- Create multiple wishlists with custom names
- Add items to wishlist from search results (one-tap action)
- One default wishlist per user ("My Wishlist")
- Move items between wishlists
- Add personal notes to wishlist items
- Mark items as purchased with timestamp
- Priority levels (high, medium, low) for items
- Share wishlist with others via link
- Cloud sync for wishlists
- Price change notifications for wishlist items
- "Out of stock" alerts
- Visual organization (grid or list view)

#### 5.2.3 Enhanced Search Features

**Requirements:**
- Save and name searches for easy reference
- Add custom tags to searches
- Favorite searches for quick access
- Search within search history by date, tags, or content
- Re-run previous searches to get updated results
- Compare results from different search dates
- Export search results as PDF or share via link

---

## 6. User Experience Requirements

### 6.1 Performance

- Image upload completion within 3 seconds on standard connection
- AI analysis completion within 10 seconds
- Product search results returned within 5 seconds per item
- App launch time under 2 seconds
- Smooth scrolling at 60fps minimum
- Image caching for faster history loading
- Progressive loading of search results
- Offline mode with cached data access

### 6.2 Accessibility

- VoiceOver support for all interactive elements
- Dynamic Type support for text scaling
- Minimum touch target size of 44x44 points
- High contrast mode support
- Descriptive alternative text for all images
- Keyboard navigation support (for iPad)
- Color-blind friendly design (don't rely solely on color for information)
- Reduced motion support

### 6.3 Error Handling & Edge Cases

- Clear error messages for failed image uploads
- Graceful handling of API failures with retry options
- Offline mode with cached data access
- Informative messaging when no items are detected in image
- Fallback UI when no product matches are found
- Network connectivity status indicator
- Rate limiting handling for API calls
- Timeout handling with user notification
- Corrupt image file handling

### 6.4 User Expectations Management

**Setting Realistic Expectations:**

Users should understand that:
- Exact match success rate will be approximately 30-60% depending on item popularity
- Older items, custom pieces, or thrifted items may not be findable
- The app will show "exact matches" when confident, and "similar alternatives" when not
- Some items may be sold out or no longer available

**Communication Strategy:**
- Clear labeling of match types (Exact Match, High Confidence, Similar Item)
- Confidence percentage displayed for each match
- Explanatory tooltips for first-time users
- Educational onboarding flow

---

## 7. Success Metrics

### 7.1 Key Performance Indicators

- **Search Success Rate** - Percentage of searches that return at least one exact or high-confidence match
  - Target: 40%+ for exact/high-confidence matches
  - Target: 90%+ for at least one similar match

- **User Retention**
  - 7-day retention: 40%+
  - 30-day retention: 25%+

- **Click-Through Rate** - Percentage of product matches that users click to view
  - Target: 15%+

- **Average Searches per User** - Number of searches per active user per month
  - Target: 5+

- **Wishlist Engagement** - Percentage of users who create wishlists
  - Target: 30%+

- **Time to First Search** - Average time from app install to first search
  - Target: Under 2 minutes

- **Conversion Rate** - Percentage of clicked products that result in purchases (if trackable)
  - Target: 5%+ (aspirational)

- **App Store Rating**
  - Target: 4.0+ stars

### 7.2 Analytics to Track

- Most searched clothing categories
- Most popular retailers in results
- Average confidence scores
- API response times and failure rates
- User flow drop-off points
- Feature usage statistics
- Peak usage times
- Geographic distribution of users

---

## 8. Technical Considerations

### 8.1 Security & Privacy

- Encrypted storage of user credentials (industry-standard hashing)
- HTTPS for all API communications (TLS 1.2+)
- User consent for photo library access (iOS permissions)
- User consent for camera access
- Automatic deletion of uploaded images after 90 days (configurable)
- GDPR and CCPA compliance
- User data export functionality (within 30 days of request)
- User data deletion functionality (within 30 days of request)
- No sharing of user data with third parties without explicit consent
- Anonymous analytics (no PII in tracking)
- Clear privacy policy and terms of service
- Secure token-based authentication
- API key security (server-side only, never in client)

### 8.2 Scalability

- Database design supports 1M+ users
- CDN for image delivery (CloudFront, Cloudflare, etc.)
- Horizontal scaling capability for API servers
- Caching layer for frequently accessed data (Redis)
- Rate limiting on API endpoints
- Database indexing strategy for fast queries
- Connection pooling for database
- Load balancing across multiple servers
- Auto-scaling based on traffic
- Database read replicas for query optimization

### 8.3 API Usage & Cost Management

- Gemini API rate limit monitoring and alerting
- Cost per search tracking and optimization
- Caching of API results to reduce redundant calls (24-hour cache)
- Fallback to cached results during API outages
- Budget alerts for API spending (daily/weekly/monthly)
- Tier limits for free vs. paid users
- Optimization of image sizes before API calls
- Batch processing where applicable

**Estimated Costs:**
- Google Gemini API: $0.002 - $0.01 per request
- SerpAPI (Google Lens): $0.05 - $0.10 per search
- Bing Visual Search: $0.03 - $0.08 per search
- **Total per complete search:** $0.15 - $0.40

**Cost Optimization Strategies:**
- Implement aggressive caching (similar images within 24 hours)
- Progressive result loading (show partial results quickly)
- User limits on free tier (e.g., 10 searches/month)
- Premium subscription model for unlimited searches

---

## 9. Development Roadmap

### 9.1 Phase 1 - MVP (Weeks 1-8)

#### Week 1-2: Foundation
- Project setup and repository creation
- iOS app scaffold with SwiftUI
- Backend API server setup (Node.js/Python)
- Database schema implementation
- Cloud storage setup
- CI/CD pipeline configuration
- Development environment setup

#### Week 3-4: Core Features
- Camera and photo upload functionality
- Image preview and basic editing UI
- Gemini API integration
- Image analysis pipeline
- Basic results display UI
- Loading states and error handling

#### Week 5-6: Search Integration
- Google Lens API (SerpAPI) integration
- Bing Visual Search integration
- Product matching algorithm
- Results aggregation and ranking
- Confidence score calculation
- Results caching implementation

#### Week 7-8: Polish & Testing
- In-app browser implementation
- Search history with local storage
- UI/UX refinement and animations
- Bug fixes and optimization
- Performance testing and optimization
- Beta testing with target users (10-20 users)
- Incorporation of beta feedback

### 9.2 Phase 2 - Enhanced Features (Weeks 9-14)

#### Week 9-10: User System
- Authentication system implementation
- User profile creation and management
- Fashion preferences interface
- Cloud sync for search history
- Account management features

#### Week 11-12: Wishlist
- Wishlist creation and management
- Add to wishlist from results
- Notes and priority features
- Wishlist sharing functionality
- Price tracking backend

#### Week 13-14: Advanced Search & Polish
- Saved searches feature
- Tagging system
- Enhanced filtering and sorting
- Price change notifications
- App Store submission preparation
- Final QA and bug fixes

---

## 10. Dependencies & Risks

### 10.1 External Dependencies

- Google Gemini API availability and pricing stability
- SerpAPI (Google Lens) rate limits and costs
- Bing Visual Search API availability
- Cloud storage provider uptime (99.9% SLA)
- Apple App Store approval process
- Third-party API terms of service changes

### 10.2 Technical Risks

| Risk | Impact | Likelihood | Mitigation |
|------|--------|-----------|------------|
| Low exact match rate (below 30%) | High - Core value proposition affected | Medium | Emphasize high-quality similar matches, add multiple search APIs, improve AI prompts |
| API costs exceed budget | High - Financial sustainability | Medium | Implement aggressive caching, usage limits, freemium model |
| Poor image quality from users | Medium - Reduced accuracy | High | Image quality guidelines, preprocessing, user education, minimum resolution requirements |
| Scalability issues at high user volume | Medium - Performance degradation | Low | Design for horizontal scaling from start, load testing, auto-scaling |
| App Store rejection | Low - Launch delay | Low | Follow Apple guidelines strictly, beta testing, legal review |
| Third-party API changes/deprecation | High - Feature breakage | Low | Abstract API layer, multiple provider support, monitoring |
| Copyright/legal issues with fashion images | Medium - Legal liability | Low | Terms of service, DMCA compliance, user content policies |

---

## 11. Open Questions

- Should we implement a freemium model with limited searches per month for free users?
- What is the acceptable cost per search to maintain profitability?
- Should we include affiliate links to retailers for monetization?
- Do we need a moderation system for user-uploaded images?
- Should we support video input in addition to still images?
- Is there value in adding a social/community feature where users can share their finds?
- Should we develop an Android version concurrently or after iOS validation?
- What is our target demographic age range and how does this affect UI/UX decisions?
- Should we partner with specific retailers for better product data?
- How do we handle international users and multi-currency support?
- Should we implement AI-powered style recommendations based on user history?

---

## 12. Appendix

### 12.1 Glossary

| Term | Definition |
|------|------------|
| Outfit Search | A single instance of a user uploading an image for analysis |
| Product Match | A purchasable item found via reverse image search that matches a clothing item |
| Exact Match | Product that appears to be the identical item shown in the uploaded image |
| Confidence Score | Numerical value (0.0-1.0) indicating how well a product matches the original item |
| Gemini Vision | Google's multimodal AI model capable of analyzing and understanding images |
| Reverse Image Search | Technology that uses an image as input to find similar or identical images online |
| MVP | Minimum Viable Product - the initial version with core features only |
| SerpAPI | Third-party API service that provides access to Google search results including Google Lens |

### 12.2 API Rate Limits & Pricing (Estimated)

| Service | Rate Limit | Est. Cost Per Call |
|---------|-----------|-------------------|
| Google Gemini Vision | 60 requests/min | $0.002 - $0.01 |
| SerpAPI (Google Lens) | 100 searches/hour | $0.05 - $0.10 |
| Bing Visual Search | Varies by tier | $0.03 - $0.08 |

**Note:** Estimated cost per complete search (including AI analysis and multiple reverse image searches): **$0.15 - $0.40**

### 12.3 Future Considerations (Post-MVP)

- Machine learning model for improved match accuracy over time
- Browser extension for desktop users
- Integration with virtual try-on technology
- Augmented reality features for outfit visualization
- Personal stylist AI recommendations based on search history
- Integration with fashion rental services (Rent the Runway, etc.)
- Sustainability scores for matched products
- Price tracking and drop alerts
- Outfit builder/creator tool
- Social features (share finds, follow other users)
- Integration with calendar for outfit planning
- Weather-based outfit recommendations
- Occasion-based filtering (work, casual, formal, etc.)
- Size recommendation engine
- Style quiz for personalized recommendations

### 12.4 Competitive Analysis

**Similar Products:**
- Pinterest Lens - Visual search but not outfit-focused
- Google Lens - General visual search
- CamFind - Visual search app
- ScreenShop (discontinued) - Similar concept but shut down

**Key Differentiators:**
- AI-powered outfit breakdown (not just whole image search)
- Multiple item identification in single image
- Aggregation across multiple search APIs for better results
- Focus specifically on fashion/clothing
- Integrated shopping experience with in-app browser
- Wishlist and organization features

---

**Document Version History:**

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | February 2026 | Product Team | Initial draft |

---

*End of Document*
