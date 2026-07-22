# Codebase Analysis Report

**Repository analyzed:** https://github.com/codejsha/spring-rest-sakila.git  
**Analyzed at:** 2026-07-22T13:16:46.756717+00:00  
**Models:** claude-sonnet-4-5 (logic) / claude-haiku-4-5 (boilerplate)  

> This report is generated automatically from `analysis_output.json` - same information, formatted for humans.

## What is this project?

The spring-rest-sakila project is a comprehensive RESTful API built on top of the classic Sakila sample database (a DVD rental store domain model). It demonstrates modern Spring Boot application development by exposing a complete set of REST endpoints for managing a DVD rental business, including catalog management (films, actors, categories), customer management, rental transactions, payments, staff, stores, and location data. The application showcases HATEOAS principles with HAL-formatted responses, JWT-based authentication and authorization, and advanced querying capabilities. It serves as both a functional DVD rental management system and a reference implementation for building enterprise-grade REST APIs with Spring Boot.

## Architecture

The application follows a clean layered architecture with clear separation of concerns. Controllers handle HTTP requests and delegate to service layer components that contain business logic. Services interact with repositories for data persistence, which are implemented using Spring Data JPA with custom QueryDSL and Blaze-Persistence extensions for complex queries. JPA entities represent the database schema, while DTOs handle data transfer between layers. MapStruct mappers provide bidirectional entity-DTO conversions. HATEOAS assemblers transform DTOs into HAL-compliant representation models with hypermedia links. The architecture supports multiple cross-cutting concerns including JWT authentication (via custom filters and providers), Redis-based caching, MDC-based request tracing, and centralized exception handling. The domain is organized into service modules (auth, catalog, customer, location, payment, rental, staff, store) with shared common components.

**Tech stack:** Spring Boot, Spring Data JPA, Spring Security, Spring HATEOAS, Spring Cache with Redis, QueryDSL (JPA and SQL), Blaze-Persistence, MapStruct, JJWT (JWT tokens), Jackson (JSON serialization), Lombok, BCrypt password encoding, JTS (Java Topology Suite for spatial data), MySQL database, SLF4J/Logback logging

## Main features

- JWT-based authentication and role-based authorization (READ, WRITE, MANAGE, ADMIN roles)
- Complete CRUD operations for actors, films, customers, staff, stores, addresses, and cities
- Film catalog management with filtering by category, rating, language, and special features
- Actor-film and film-category relationship management
- DVD rental workflow including checkout and return processing
- Automatic payment creation upon rental transactions
- Customer payment and rental history tracking with date and status filtering
- Sales reporting aggregated by category and by store
- Store inventory checking and staff assignment management
- HATEOAS hypermedia links for resource navigation
- Redis caching for frequently accessed data
- Full-text search support for film titles and descriptions
- Spatial data support for location coordinates

## Noteworthy aspects

- Comprehensive HATEOAS implementation with 16 custom assemblers providing HAL-formatted responses with hypermedia links
- Advanced repository pattern with custom QueryDSL and Blaze-Persistence implementations for complex queries and aggregations
- Extensive use of Java enums with database converters for type-safe domain modeling (Category, Country, Language, FilmRating, SpecialFeature, UserRole)
- MapStruct-based mapping layer with custom qualifiers and specialized mapping methods
- Redis caching with JSON serialization and 1-minute TTL for performance optimization
- JWT authentication with custom Spring Security filters, providers, and tokens
- MDC-based distributed tracing with unique request IDs for log correlation
- Centralized exception handling with standardized ProblemDetail error responses
- Role-based access control with granular permissions (ROLE_MANAGE for read operations, ROLE_ADMIN for write operations)
- Embedded value objects (FullName) for reusable domain components
- Custom Jackson serializers for specialized formatting (null-to-empty-string, year-only dates)
- Updatable interface pattern for partial entity updates
- Well-organized domain-driven design with service modules aligned to business capabilities
- No high-complexity files despite 188 files and nearly 10,000 lines of code, indicating good code quality and maintainability
- Some repository implementations are stubs (CustomAddressRepositoryImpl returns null/empty), suggesting ongoing development
- Comprehensive validation using Bean Validation annotations throughout DTOs

## Numbers at a glance

| Metric | Value |
|---|---|
| Files analyzed | 188 |
| Total lines of code | 9,946 |
| Methods extracted | 297 |
| Extraction verified against source | 96.6% |

---

## File-by-file analysis

### Assembler (16 files)

#### ActorDetailsRepresentationModelAssembler.java

`src/main/java/com/example/app/services/catalog/assembler/ActorDetailsRepresentationModelAssembler.java`

Converts ActorDetailsDto.ActorDetails domain objects into ActorDetailsDto.ActorDetailsResponse HAL representation models with HATEOAS links. Provides self-referential links and navigation links to related actor and actor list resources.

*complexity: low | 42 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms an ActorDetails DTO into a HAL response model with self, actor, and actor list links. |

#### ActorRepresentationModelAssembler.java

`src/main/java/com/example/app/services/catalog/assembler/ActorRepresentationModelAssembler.java`

Converts ActorDto.Actor domain objects into ActorDto.ActorResponse HAL representation models with comprehensive CRUD operation links. Provides both individual and collection model transformations with detailed link metadata.

*complexity: low | 52 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms an Actor DTO into a HAL response model with self, update, delete, details, create, and actor list links, each with HTTP method and title metadata. |
| `toCollectionModel` | Transforms a collection of Actor DTOs into a HAL collection model with a self-referential link to the actor list endpoint. |

#### FilmDetailsRepresentationModelAssembler.java

`src/main/java/com/example/app/services/catalog/assembler/FilmDetailsRepresentationModelAssembler.java`

Converts FilmDetailsDto.FilmDetails domain objects into FilmDetailsDto.FilmDetailsResponse HAL representation models with HATEOAS links. Provides navigation links to related film and film list resources.

*complexity: low | 34 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms a FilmDetails DTO into a HAL response model with self, film, and film list links. |

#### FilmRepresentationModelAssembler.java

`src/main/java/com/example/app/services/catalog/assembler/FilmRepresentationModelAssembler.java`

Converts FilmDto.Film domain objects into FilmDto.FilmResponse HAL representation models with HATEOAS links. Provides both individual and collection model transformations with navigation to film list.

*complexity: low | 43 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms a Film DTO into a HAL response model with self and film list links. |
| `toCollectionModel` | Transforms a collection of Film DTOs into a HAL collection model with a self-referential link to the film list endpoint. |

#### CustomerDetailsRepresentationModelAssembler.java

`src/main/java/com/example/app/services/customer/assembler/CustomerDetailsRepresentationModelAssembler.java`

Converts CustomerDetailsDto.CustomerDetails domain objects into CustomerDetailsDto.CustomerDetailsResponse HAL representation models with HATEOAS links. Provides navigation links to related customer and customer list resources.

*complexity: low | 34 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms a CustomerDetails DTO into a HAL response model with self, customer, and customer list links. |

#### CustomerRepresentationModelAssembler.java

`src/main/java/com/example/app/services/customer/assembler/CustomerRepresentationModelAssembler.java`

Converts CustomerDto.Customer domain objects into CustomerDto.CustomerResponse HAL representation models with HATEOAS links. Provides navigation links to customer and customer list resources.

*complexity: low | 32 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms a Customer DTO into a HAL response model with self and customer list links. |

#### AddressRepresentationModelAssembler.java

`src/main/java/com/example/app/services/location/assembler/AddressRepresentationModelAssembler.java`

Converts AddressDto.Address domain objects into AddressDto.AddressResponse HAL representation models with HATEOAS links. Provides both individual and collection model transformations with navigation to address list.

*complexity: low | 43 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms an Address DTO into a HAL response model with self and address list links. |
| `toCollectionModel` | Transforms a collection of Address DTOs into a HAL collection model with a self-referential link to the address list endpoint. |

#### CityRepresentationModelAssembler.java

`src/main/java/com/example/app/services/location/assembler/CityRepresentationModelAssembler.java`

Converts CityDto.City domain objects into CityDto.CityResponse HAL representation models with HATEOAS links. Provides navigation links to city and address list resources.

*complexity: low | 32 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms a City DTO into a HAL response model with self and address list links. |

#### PaymentRepresentationModelAssembler.java

`src/main/java/com/example/app/services/payment/assembler/PaymentRepresentationModelAssembler.java`

Converts PaymentDto.Payment domain objects into PaymentDto.PaymentResponse HAL representation models with HATEOAS links. Provides navigation links to payment and payment list resources.

*complexity: low | 32 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms a Payment DTO into a HAL response model with self and payment list links. |

#### RentalRepresentationModelAssembler.java

`src/main/java/com/example/app/services/rental/assembler/RentalRepresentationModelAssembler.java`

Converts RentalDto.Rental domain objects into RentalDto.RentalResponse HAL representation models with HATEOAS links. Provides navigation links to rental and rental list resources.

*complexity: low | 32 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms a Rental DTO into a HAL response model with self and rental list links. |

#### StaffDetailsRepresentationModelAssembler.java

`src/main/java/com/example/app/services/staff/assembler/StaffDetailsRepresentationModelAssembler.java`

Converts StaffDetailsDto.StaffDetails domain objects into StaffDetailsDto.StaffDetailsResponse HAL representation models with HATEOAS links. Provides navigation links to related staff and staff list resources.

*complexity: low | 34 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms a StaffDetails DTO into a HAL response model with self, staff, and staff list links. |

#### StaffRepresentationModelAssembler.java

`src/main/java/com/example/app/services/staff/assembler/StaffRepresentationModelAssembler.java`

Converts StaffDto.Staff domain objects into StaffDto.StaffResponse HAL representation models with HATEOAS links. Provides both individual and collection model transformations with navigation to staff list.

*complexity: low | 40 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Transforms a Staff DTO into a HAL response model with self and staff list links. |
| `toCollectionModel` | Transforms a collection of Staff DTOs into a HAL collection model (delegates to parent implementation). |

#### CategorySalesRepresentationModelAssembler.java

`src/main/java/com/example/app/services/store/assembler/CategorySalesRepresentationModelAssembler.java`

Converts CategorySalesDto.CategorySales domain objects into HAL-compliant CategorySalesDto.CategorySalesResponse representation models for REST API responses. Adds self-referential and cross-linked navigation links to category and store sales reports.

*complexity: low | 40 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Converts a CategorySales entity into a CategorySalesResponse model and embeds the entity data within it. |
| `toCollectionModel` | Converts an iterable of CategorySales entities into a CollectionModel and adds self-link to category sales report and cross-link to store sales report. |

#### StoreDetailsRepresentationModelAssembler.java

`src/main/java/com/example/app/services/store/assembler/StoreDetailsRepresentationModelAssembler.java`

Converts StoreDetailsDto.StoreDetails domain objects into HAL-compliant StoreDetailsDto.StoreDetailsResponse representation models. Provides detailed store information with navigation links to related store data and store list.

*complexity: low | 34 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Converts a StoreDetails entity into a StoreDetailsResponse model, embeds the entity data, and adds self-link, store link, and store list link. |

#### StoreRepresentationModelAssembler.java

`src/main/java/com/example/app/services/store/assembler/StoreRepresentationModelAssembler.java`

Converts StoreDto.Store domain objects into HAL-compliant StoreDto.StoreResponse representation models for REST API responses. Adds navigation links to individual store details and the store list collection.

*complexity: low | 32 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Converts a Store entity into a StoreResponse model, embeds the entity data, and adds self-link and store list link. |

#### StoreSalesRepresentationModelAssembler.java

`src/main/java/com/example/app/services/store/assembler/StoreSalesRepresentationModelAssembler.java`

Converts StoreSalesDto.StoreSales domain objects into HAL-compliant StoreSalesDto.StoreSalesResponse representation models for REST API responses. Adds self-referential and cross-linked navigation links to store and category sales reports.

*complexity: low | 40 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `toModel` | Converts a StoreSales entity into a StoreSalesResponse model and embeds the entity data within it. |
| `toCollectionModel` | Converts an iterable of StoreSales entities into a CollectionModel and adds self-link to store sales report and cross-link to category sales report. |

### Config (6 files)

#### SpringRestSakilaApplication.java

`src/main/java/com/example/app/SpringRestSakilaApplication.java`

This is the main entry point for the Spring Boot application. It bootstraps the entire Spring REST Sakila application using Spring Boot's auto-configuration mechanism.

*complexity: low | 11 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `main` | The application entry point that launches the Spring Boot application by delegating to SpringApplication.run(). |

#### AuthConfig.java

`src/main/java/com/example/app/config/AuthConfig.java`

Spring Security authentication configuration that sets up JWT-based authentication. Defines beans for password encoding using BCrypt and an AuthenticationManager that delegates to a custom JWT authentication provider.

*complexity: low | 26 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `passwordEncoder` | Creates a BCryptPasswordEncoder bean for hashing and verifying passwords. |
| `authenticationManager` | Creates an AuthenticationManager bean configured with the JWT authentication provider for handling authentication requests. |

#### LoggingFilterConfig.java

`src/main/java/com/example/app/config/LoggingFilterConfig.java`

Configures HTTP request logging filters for the application. Sets up both a custom MDC logging filter with highest precedence and Spring's CommonsRequestLoggingFilter with detailed request information capture.

*complexity: low | 28 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mdcLoggingFilter` | Creates a custom MDC logging filter bean with the highest execution precedence to ensure it runs first in the filter chain. |
| `commonsRequestLoggingFilter` | Creates a Spring CommonsRequestLoggingFilter configured to log query strings, client info, headers, and request payload up to 1000 characters. |

#### PersistenceConfig.java

`src/main/java/com/example/app/config/PersistenceConfig.java`

Configures JPA repositories and multiple query frameworks including QueryDSL (JPA and SQL variants), Blaze-Persistence, and MySQL-specific query factories. Enables JPA repositories across all service modules and provides factory beans for different query execution strategies.

*complexity: low | 77 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `jpaQueryFactory` | Creates a QueryDSL JPAQueryFactory bean for type-safe JPA queries using the injected EntityManager. |
| `sqlQueryFactory` | Creates a QueryDSL SQLQueryFactory bean for native SQL queries with Spring connection management. |
| `mysqlQueryFactory` | Creates a MySQL-specific QueryDSL factory bean for MySQL dialect queries. |
| `querydslMySQLConfiguration` | Configures QueryDSL for MySQL with schema printing enabled and Spring exception translation. |
| `blazeJPAQueryFactory` | Creates a Blaze-Persistence query factory for advanced JPA queries with entity view support. |
| `criteriaBuilderFactory` | Creates a Blaze-Persistence CriteriaBuilderFactory for building complex criteria queries. |

#### RedisConfig.java

`src/main/java/com/example/app/config/RedisConfig.java`

Configures Redis as a caching provider with JSON serialization support. Sets up Redis connection factory, RedisTemplate, and cache configuration with 1-minute TTL, using Jackson for JSON serialization with type information and Java 8 time support.

*complexity: low | 58 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `redisConnectionFactory` | Creates a Lettuce-based Redis connection factory configured with host, port, and password from Spring Boot properties. |
| `redisTemplate` | Creates a generic RedisTemplate bean for interacting with Redis using byte array keys and values. |
| `redisCacheConfiguration` | Configures Redis cache with 1-minute TTL, JSON serialization using Jackson with polymorphic type handling, and disables caching of null values. |

#### SecurityFilterConfig.java

`src/main/java/com/example/app/config/SecurityFilterConfig.java`

Configures Spring Security filter chain with JWT-based stateless authentication. Permits public access to the login endpoint while requiring authentication for all other requests, and disables session management, CSRF, CORS, and form login.

*complexity: low | 31 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `filterChain` | Configures the security filter chain with JWT authentication, stateless session management, and authorization rules that permit /login and authenticate all other requests. |

### Constant (8 files)

#### Category.java

`src/main/java/com/example/app/common/constant/Category.java`

Enum defining film categories with 17 predefined values (Action, Comedy, Drama, etc.). Provides static lookup maps for efficient retrieval by ID or category name, supporting both case-sensitive and case-insensitive lookups.

*complexity: low | 61 lines | confidence: 0.0%*

| Method | What it does |
|---|---|
| `ID_MAP` | Static unmodifiable map enabling O(1) lookup of Category enum values by their integer ID. |
| `CATEGORY_MAP` | Static unmodifiable map enabling O(1) lookup of Category enum values by their exact category name. |
| `CATEGORY_LOWER_MAP` | Static unmodifiable map enabling O(1) case-insensitive lookup of Category enum values by lowercase category name. |

#### Country.java

`src/main/java/com/example/app/common/constant/Country.java`

Enum defining 109 countries with ID and name mappings. Provides static lookup maps and a utility method to replace country IDs with country names in strings using regex pattern matching.

*complexity: low | 263 lines | confidence: 33.3%*

| Method | What it does |
|---|---|
| `ID_MAP` | Static unmodifiable map enabling O(1) lookup of Country enum values by their integer ID. |
| `COUNTRY_MAP` | Static unmodifiable map enabling O(1) lookup of Country enum values by their country name. |
| `replaceCountryIdToCountryInString` | Replaces the last numeric sequence in a string (interpreted as a country ID) with the corresponding country name using regex pattern matching. |

#### ErrorCode.java

`src/main/java/com/example/app/common/constant/ErrorCode.java`

Enum defining application error codes with associated error levels, HTTP status codes, and descriptive phrases. Supports four error scenarios: generic error, generic warning, resource not found, and resource not available.

*complexity: low | 19 lines*

#### ErrorLevel.java

`src/main/java/com/example/app/common/constant/ErrorLevel.java`

Enum defining three error severity levels (INFO, WARN, ERROR) with associated integer IDs and display names. Used to categorize the severity of application errors.

*complexity: low | 15 lines*

#### FilmRating.java

`src/main/java/com/example/app/common/constant/FilmRating.java`

Enum defining film ratings (G, PG, PG-13, R, NC-17) with a static lookup map for efficient retrieval by rating string. Supports MPAA film rating standards.

*complexity: low | 34 lines | confidence: 0.0%*

| Method | What it does |
|---|---|
| `RATING_MAP` | Static unmodifiable map enabling O(1) lookup of FilmRating enum values by their rating string. |

#### HalRelation.java

`src/main/java/com/example/app/common/constant/HalRelation.java`

Utility class defining HAL (Hypertext Application Language) relation names as string constants for HATEOAS links. Covers relations for all major domain entities (actors, films, customers, locations, payments, rentals, staff, stores).

*complexity: low | 50 lines*

#### Language.java

`src/main/java/com/example/app/common/constant/Language.java`

Enum defining supported languages (English, Italian, Japanese, Mandarin, French, German) with ID and name mappings. Provides static lookup maps for efficient retrieval by ID or language name.

*complexity: low | 39 lines | confidence: 0.0%*

| Method | What it does |
|---|---|
| `ID_MAP` | Static unmodifiable map enabling O(1) lookup of Language enum values by their integer ID. |
| `LANGUAGE_MAP` | Static unmodifiable map enabling O(1) lookup of Language enum values by their language name. |

#### SpecialFeature.java

`src/main/java/com/example/app/common/constant/SpecialFeature.java`

Enum defining film special features (Trailers, Commentaries, Deleted Scenes, Behind the Scenes) with a static lookup map for efficient retrieval by feature name.

*complexity: low | 30 lines | confidence: 0.0%*

| Method | What it does |
|---|---|
| `FEATURE_MAP` | Static unmodifiable map enabling O(1) lookup of SpecialFeature enum values by their feature name. |

### Controller (10 files)

#### LoginController.java

`src/main/java/com/example/app/services/auth/controller/LoginController.java`

REST controller that handles user authentication. Provides a login endpoint that validates credentials, generates a JWT token, and returns it in the Authorization header.

*complexity: low | 33 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `userLogin` | Authenticates a user with email and password, generates a JWT token, and returns it as a Bearer token in the response headers. |

#### ActorController.java

`src/main/java/com/example/app/services/catalog/controller/ActorController.java`

REST controller managing actor resources and their relationships with films. Provides CRUD operations for actors, film associations, and supports filtering and searching. Uses HATEOAS for hypermedia links.

*complexity: low | 167 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getActorList` | Retrieves a paginated list of all actors with default page size of 10. |
| `addActor` | Creates a new actor and returns a 201 Created response with the location URI. |
| `getActorFilmList` | Retrieves a paginated list of films for a specific actor with optional filtering by category, release year, and rating. |
| `addActorFilm` | Associates an existing film with an actor by creating a film-actor relationship. |
| `deleteActorFilm` | Removes the association between an actor and a film. |
| `searchActorByName` | Searches for actors by name using a POST request with the search term in the request body. |

#### FilmController.java

`src/main/java/com/example/app/services/catalog/controller/FilmController.java`

REST controller managing film resources and their relationships with actors. Provides CRUD operations for films with filtering capabilities and read-only access to film-actor associations. Uses HATEOAS for hypermedia links.

*complexity: low | 113 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getFilmList` | Retrieves a paginated list of films with optional filtering by category, release year, and rating. |
| `addFilm` | Creates a new film and returns a 201 Created response with the location URI. |
| `getFilmActorList` | Retrieves a paginated list of actors associated with a specific film. |
| `getFilmDetails` | Retrieves detailed information about a specific film including extended attributes. |

#### CustomerController.java

`src/main/java/com/example/app/services/customer/controller/CustomerController.java`

REST controller managing customer resources and their related payments and rentals. Provides CRUD operations for customers and read-only access to customer payment and rental history with filtering capabilities. All endpoints require ROLE_MANAGE access.

*complexity: low | 107 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getCustomerList` | Retrieves a paginated list of all customers. |
| `addCustomer` | Creates a new customer and returns a 201 Created response with the location URI. |
| `getCustomerPaymentList` | Retrieves all payments for a specific customer with optional date range filtering. |
| `getCustomerRentalList` | Retrieves all rentals for a specific customer with optional filtering by rental status and date range. |

#### LocationController.java

`src/main/java/com/example/app/services/location/controller/LocationController.java`

REST controller managing location-related resources including addresses and cities. Provides CRUD operations for both addresses and cities with separate endpoints. Uses HATEOAS for hypermedia links.

*complexity: low | 117 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getAddressList` | Retrieves a paginated list of all addresses. |
| `addAddress` | Creates a new address and returns a 201 Created response with the location URI. |
| `getCityList` | Retrieves a paginated list of all cities. |
| `addCity` | Creates a new city and returns a 201 Created response with the location URI. |

#### PaymentController.java

`src/main/java/com/example/app/services/payment/controller/PaymentController.java`

REST controller managing payment resources. Provides read, update, and delete operations for payments. All endpoints require ROLE_MANAGE access. Does not support creating new payments directly (likely created through rental process).

*complexity: low | 63 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getPaymentList` | Retrieves a paginated list of all payments. |
| `getPayment` | Retrieves a specific payment by its ID. |
| `updatePayment` | Updates an existing payment record. |

#### RentalController.java

`src/main/java/com/example/app/services/rental/controller/RentalController.java`

REST controller managing DVD rental operations. Provides CRUD operations for rentals and a special endpoint for processing DVD returns. All endpoints require ROLE_MANAGE access.

*complexity: low | 81 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getRentalList` | Retrieves a paginated list of all rentals. |
| `rentDvd` | Creates a new rental record, defaulting the rental date to current time if not provided. |
| `updateRental` | Updates an existing rental record using model attributes. |
| `returnDvd` | Processes a DVD return, defaulting the return date to current time if not provided. |

#### StaffController.java

`src/main/java/com/example/app/services/staff/controller/StaffController.java`

REST controller managing staff resources. Provides CRUD operations for staff members with role-based access control distinguishing between ROLE_MANAGE (read) and ROLE_ADMIN (write) operations.

*complexity: low | 77 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getStaffList` | Retrieves a paginated list of all staff members. |
| `addStaff` | Creates a new staff member and returns a 201 Created response with the location URI. |
| `updateStaff` | Updates an existing staff member record. |
| `deleteStaff` | Deletes a staff member by calling the service's removeStaff method. |

#### ReportController.java

`src/main/java/com/example/app/services/store/controller/ReportController.java`

REST controller providing read-only reporting endpoints for sales analytics. Generates sales reports aggregated by category and by store. All endpoints require ROLE_MANAGE access.

*complexity: low | 38 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `reportSalesByCategory` | Generates a sales report aggregated by film category. |
| `reportSalesByStore` | Generates a sales report aggregated by store location. |

#### StoreController.java

`src/main/java/com/example/app/services/store/controller/StoreController.java`

REST controller managing store resources and their staff associations. Provides CRUD operations for stores and staff assignments with role-based access control distinguishing between ROLE_MANAGE (read) and ROLE_ADMIN (write) operations.

*complexity: low | 121 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getStoreList` | Retrieves a paginated list of all stores. |
| `addStore` | Creates a new store and returns a 201 Created response with the location URI. |
| `getStoreStaffList` | Retrieves all staff members assigned to a specific store. |
| `addStoreStaff` | Assigns an existing staff member to a store. |
| `updateStoreStaff` | Updates the staff assignment for a store (purpose unclear without service implementation details). |
| `deleteStoreStaff` | Removes a staff member's assignment from a store. |

### Converter (7 files)

#### UserRoleConverter.java

`src/main/java/com/example/app/services/auth/domain/converter/UserRoleConverter.java`

JPA attribute converter that serializes an EnumSet of UserRole objects to/from comma-separated strings in the database. Converts between the application's EnumSet representation and a database-friendly string format.

*complexity: low | 32 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `convertToDatabaseColumn` | Converts an EnumSet of UserRole to a comma-separated string of role authorities for database storage. |
| `convertToEntityAttribute` | Parses a comma-separated string from the database back into an EnumSet of UserRole objects. |

#### CategoryConverter.java

`src/main/java/com/example/app/services/catalog/domain/converter/CategoryConverter.java`

JPA attribute converter that maps Category enum constants to/from their integer IDs in the database. Provides bidirectional conversion between the application's Category enum and database integer representation.

*complexity: low | 24 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `convertToDatabaseColumn` | Converts a Category enum to its integer ID for database storage. |
| `convertToEntityAttribute` | Looks up a Category enum by its integer ID from the database using a static ID_MAP. |

#### FilmRatingConverter.java

`src/main/java/com/example/app/services/catalog/domain/converter/FilmRatingConverter.java`

JPA attribute converter that maps FilmRating enum constants to/from their string representations in the database. Enables transparent conversion between the application's FilmRating enum and database string format.

*complexity: low | 24 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `convertToDatabaseColumn` | Converts a FilmRating enum to its string rating value for database storage. |
| `convertToEntityAttribute` | Looks up a FilmRating enum by its string rating from the database using a static RATING_MAP. |

#### SpecialFeatureConverter.java

`src/main/java/com/example/app/services/catalog/domain/converter/SpecialFeatureConverter.java`

JPA attribute converter that serializes an EnumSet of SpecialFeature objects to/from comma-separated strings in the database. Handles nullable collections, returning null for null inputs rather than throwing exceptions.

*complexity: low | 32 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `convertToDatabaseColumn` | Converts an EnumSet of SpecialFeature to a comma-separated string for database storage, returning null if the input is null. |
| `convertToEntityAttribute` | Parses a comma-separated string from the database back into an EnumSet of SpecialFeature objects, returning null if the input is null. |

#### CountryConverter.java

`src/main/java/com/example/app/services/location/domain/converter/CountryConverter.java`

JPA attribute converter that maps Country enum constants to/from their integer IDs in the database. Provides bidirectional conversion between the application's Country enum and database integer representation.

*complexity: low | 24 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `convertToDatabaseColumn` | Converts a Country enum to its integer ID for database storage. |
| `convertToEntityAttribute` | Looks up a Country enum by its integer ID from the database using a static ID_MAP. |

#### GeometryConverter.java

`src/main/java/com/example/app/services/location/domain/converter/GeometryConverter.java`

JPA attribute converter that serializes JTS Point geometry objects to/from Well-Known Binary (WKB) format for database storage. Enables transparent persistence of spatial coordinates.

*complexity: low | 34 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `convertToDatabaseColumn` | Converts a JTS Point geometry to its WKB byte array representation for database storage. |
| `convertToEntityAttribute` | Parses a WKB byte array from the database back into a JTS Point geometry object, returning null if parsing fails or the geometry is not a Point. |

#### LanguageConverter.java

`src/main/java/com/example/app/services/location/domain/converter/LanguageConverter.java`

JPA attribute converter that maps Language enum constants to/from their integer IDs in the database. Provides bidirectional conversion with a fallback to Language.NONE for null database values.

*complexity: low | 25 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `convertToDatabaseColumn` | Converts a Language enum to its integer ID for database storage. |
| `convertToEntityAttribute` | Looks up a Language enum by its integer ID from the database, returning Language.NONE as a default if the ID is null. |

### Dto (25 files)

#### ErrorResponseDto.java

`src/main/java/com/example/app/common/domain/dto/ErrorResponseDto.java`

A DTO that extends Spring's ProblemDetail to provide standardized error responses. It offers a factory method to create ProblemDetail instances from ErrorCode enums, mapping error codes to appropriate HTTP status codes and error messages.

*complexity: low | 12 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `of` | Factory method that creates a ProblemDetail instance from an ErrorCode, setting the HTTP status and error message details. |

#### FullName.java

`src/main/java/com/example/app/common/domain/dto/FullName.java`

A reusable DTO representing a person's full name with first and last name fields. It includes validation constraints and Lombok annotations for boilerplate generation.

*complexity: low | 23 lines*

#### NullCheckable.java

`src/main/java/com/example/app/common/domain/dto/NullCheckable.java`

A marker interface that defines a contract for DTOs to check if all their fields are null. Used for validation of optional filter or update objects.

*complexity: low | 5 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `areAllFieldsNull` | Returns true if all fields in the implementing DTO are null, false otherwise. |

#### Updatable.java

`src/main/java/com/example/app/common/domain/dto/Updatable.java`

A generic interface that defines a contract for DTOs to update entity objects. Enables polymorphic update operations across different entity types.

*complexity: low | 5 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates the provided entity object with values from the implementing DTO. |

#### AuthorityDto.java

`src/main/java/com/example/app/services/auth/domain/dto/AuthorityDto.java`

A container DTO for authentication-related data transfer objects including Authority, User, and Login inner classes. Handles user credentials, roles, and authority information with validation and custom equality logic.

*complexity: low | 100 lines*

#### ActorDetailsDto.java

`src/main/java/com/example/app/services/catalog/domain/dto/ActorDetailsDto.java`

A DTO for detailed actor information including films grouped by category. Contains two inner classes: ActorDetails for data and ActorDetailsResponse for HATEOAS representation.

*complexity: low | 95 lines*

#### ActorDto.java

`src/main/java/com/example/app/services/catalog/domain/dto/ActorDto.java`

A DTO for actor information with three inner classes: Actor for full actor data, ActorRequest for creation/update requests, and ActorResponse for HATEOAS responses.

*complexity: low | 112 lines*

#### CategoryDto.java

`src/main/java/com/example/app/services/catalog/domain/dto/CategoryDto.java`

A DTO for film category information with a single Category inner class. Handles category ID, name, and last update timestamp with enum conversion.

*complexity: low | 48 lines*

#### FilmDetailsDto.java

`src/main/java/com/example/app/services/catalog/domain/dto/FilmDetailsDto.java`

A DTO for detailed film information including actors and category. Contains FilmDetails inner class with comprehensive film metadata and FilmDetailsResponse for HATEOAS representation.

*complexity: low | 131 lines*

#### FilmDto.java

`src/main/java/com/example/app/services/catalog/domain/dto/FilmDto.java`

A comprehensive DTO for film information with multiple inner classes: Film for full data, FilmRequest for creation/update, FilmResponse for HATEOAS, FilmCategory, FilmActor, FilmText, and FilterOption for filtering.

*complexity: moderate | 379 lines*

#### CustomerDetailsDto.java

`src/main/java/com/example/app/services/customer/domain/dto/CustomerDetailsDto.java`

A DTO for detailed customer information including address and location details. Contains CustomerDetails inner class with customer profile data and CustomerDetailsResponse for HATEOAS representation.

*complexity: low | 134 lines*

#### CustomerDto.java

`src/main/java/com/example/app/services/customer/domain/dto/CustomerDto.java`

A DTO for customer information with three inner classes: Customer for full data, CustomerRequest for creation/update, and CustomerResponse for HATEOAS responses.

*complexity: low | 166 lines*

#### AddressDto.java

`src/main/java/com/example/app/services/location/domain/dto/AddressDto.java`

Defines three nested DTO classes for address data transfer: Address (full entity representation), AddressRequest (for create/update operations), and AddressResponse (HATEOAS-enabled response wrapper). Includes validation constraints, custom serialization for null values, and relationship mappings to City entities.

*complexity: low | 175 lines*

#### CityDto.java

`src/main/java/com/example/app/services/location/domain/dto/CityDto.java`

Defines three nested DTO classes for city data: City (full representation with Country enum), CityRequest (for create/update), and CityResponse (HATEOAS wrapper). Manages city-to-country relationships and includes validation constraints.

*complexity: low | 123 lines*

#### CountryDto.java

`src/main/java/com/example/app/services/location/domain/dto/CountryDto.java`

Defines a single Country DTO class representing country data with enum-based country ID and converter annotation. Minimal structure focused on country identification and metadata.

*complexity: low | 48 lines*

#### LanguageDto.java

`src/main/java/com/example/app/services/location/domain/dto/LanguageDto.java`

Defines a single Language DTO class representing language data with enum-based language ID. Minimal structure for language identification and metadata.

*complexity: low | 45 lines*

#### PaymentDto.java

`src/main/java/com/example/app/services/payment/domain/dto/PaymentDto.java`

Defines three nested DTO classes for payment data: Payment (full entity representation), PaymentRequest (for create/update), and PaymentResponse (HATEOAS wrapper). Manages relationships to Customer, Staff, and Rental entities with BigDecimal amount handling.

*complexity: low | 158 lines*

#### RentalDto.java

`src/main/java/com/example/app/services/rental/domain/dto/RentalDto.java`

Defines five nested DTO classes for rental operations: Rental (full entity), RentalCreateRequest (for new rentals), RentalUpdateRequest (for updates), ReturnCreateRequest (for returns), and RentalResponse (HATEOAS wrapper). Manages relationships to Inventory, Customer, and Staff.

*complexity: low | 222 lines*

#### StaffDetailsDto.java

`src/main/java/com/example/app/services/staff/domain/dto/StaffDetailsDto.java`

Defines two nested DTO classes for staff detail views: StaffDetails (flattened staff information with address and location data) and StaffDetailsResponse (HATEOAS wrapper). Provides a denormalized view combining staff, address, and location information.

*complexity: low | 127 lines*

#### StaffDto.java

`src/main/java/com/example/app/services/staff/domain/dto/StaffDto.java`

Defines three nested DTO classes for staff data: Staff (full entity with embedded FullName), StaffRequest (for create/update), and StaffResponse (HATEOAS wrapper). Manages relationships to Address, Store, and Authority entities.

*complexity: low | 186 lines*

#### CategorySalesDto.java

`src/main/java/com/example/app/services/store/domain/dto/CategorySalesDto.java`

Defines two nested DTO classes for sales reporting: CategorySales (category and total sales amount) and CategorySalesResponse (HATEOAS wrapper). Provides aggregated sales data by film category.

*complexity: low | 86 lines*

#### InventoryDto.java

`src/main/java/com/example/app/services/store/domain/dto/InventoryDto.java`

Defines a single Inventory DTO class representing inventory items with relationships to Film and Store entities. No Request or Response wrapper classes defined.

*complexity: low | 59 lines*

#### StoreDetailsDto.java

`src/main/java/com/example/app/services/store/domain/dto/StoreDetailsDto.java`

Defines two nested DTO classes for store detail views: StoreDetails (flattened store information) and StoreDetailsResponse (HATEOAS wrapper). Provides a denormalized view combining store, manager, and address information.

*complexity: low | 80 lines*

#### StoreDto.java

`src/main/java/com/example/app/services/store/domain/dto/StoreDto.java`

Defines three nested DTO classes for store data: Store (full entity representation), StoreRequest (for create/update), and StoreResponse (HATEOAS wrapper). Manages relationships to Staff (manager) and Address entities.

*complexity: low | 126 lines*

#### StoreSalesDto.java

`src/main/java/com/example/app/services/store/domain/dto/StoreSalesDto.java`

This DTO file defines two nested classes for representing store sales data: StoreSales contains the core sales information (store name, manager, and total sales amount), while StoreSalesResponse wraps StoreSales in a HATEOAS RepresentationModel for REST API responses. The response class supports HAL-formatted JSON with unwrapped sales data and HATEOAS links.

*complexity: low | 89 lines*

### Entity (20 files)

#### FullName.java

`src/main/java/com/example/app/common/domain/entity/FullName.java`

An embeddable JPA entity representing a person's full name with first and last name fields. This is a reusable value object designed to be embedded in other entities.

*complexity: low | 28 lines*

#### AuthorityEntity.java

`src/main/java/com/example/app/services/auth/domain/entity/AuthorityEntity.java`

JPA entity representing user authentication credentials and role authorities. Stores email, password, and a set of user roles with custom enum conversion.

*complexity: low | 64 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `equals` | Compares AuthorityEntity instances based on authorityId, email, and authority fields using Guava's Objects utility. |
| `hashCode` | Generates hash code based on authorityId, email, and authority fields for use in collections. |

#### ActorEntity.java

`src/main/java/com/example/app/services/catalog/domain/entity/ActorEntity.java`

JPA entity representing a film actor with embedded full name and automatic timestamp tracking. Implements the Updatable interface for partial updates.

*complexity: low | 64 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates the actor's full name and last update timestamp from another ActorEntity instance. |
| `equals` | Compares ActorEntity instances based on actorId, fullName, and lastUpdate fields. |
| `hashCode` | Generates hash code based on actorId, fullName, and lastUpdate fields. |

#### CategoryEntity.java

`src/main/java/com/example/app/services/catalog/domain/entity/CategoryEntity.java`

JPA entity representing film categories with enum-based category ID and automatic timestamp tracking. Implements the Updatable interface.

*complexity: low | 68 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates the category name and last update timestamp from another CategoryEntity instance. |
| `equals` | Compares CategoryEntity instances based on categoryId, name, and lastUpdate fields. |
| `hashCode` | Generates hash code based on categoryId, name, and lastUpdate fields. |

#### FilmActorEntity.java

`src/main/java/com/example/app/services/catalog/domain/entity/FilmActorEntity.java`

JPA entity representing the many-to-many relationship between films and actors using a composite primary key. Implements the Updatable interface.

*complexity: low | 82 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates the actor ID, film ID, and last update timestamp from another FilmActorEntity instance. |
| `equals` | Compares FilmActorEntity instances based on actorId, filmId, and lastUpdate fields. |
| `hashCode` | Generates hash code based on actorId, filmId, and lastUpdate fields. |

#### FilmActorEntityPK.java

`src/main/java/com/example/app/services/catalog/domain/entity/FilmActorEntityPK.java`

Composite primary key class for the FilmActorEntity many-to-many relationship, containing actor ID and film ID.

*complexity: low | 43 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `equals` | Compares FilmActorEntityPK instances based on actorId and filmId fields. |
| `hashCode` | Generates hash code based on actorId and filmId fields. |

#### FilmCategoryEntity.java

`src/main/java/com/example/app/services/catalog/domain/entity/FilmCategoryEntity.java`

JPA entity representing the many-to-many relationship between films and categories using a composite primary key with enum-based category ID. Implements the Updatable interface.

*complexity: low | 82 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates the category ID and last update timestamp from another FilmCategoryEntity instance. |
| `equals` | Compares FilmCategoryEntity instances based on filmId, categoryId, and lastUpdate fields. |
| `hashCode` | Generates hash code based on filmId, categoryId, and lastUpdate fields. |

#### FilmCategoryEntityPK.java

`src/main/java/com/example/app/services/catalog/domain/entity/FilmCategoryEntityPK.java`

Composite primary key class for the FilmCategoryEntity many-to-many relationship, containing film ID and enum-based category ID.

*complexity: low | 40 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `equals` | Compares FilmCategoryEntityPK instances based on filmId and categoryId fields. |
| `hashCode` | Generates hash code based on filmId and categoryId fields. |

#### FilmEntity.java

`src/main/java/com/example/app/services/catalog/domain/entity/FilmEntity.java`

JPA entity representing a film with comprehensive metadata including title, description, rental information, ratings, and special features. Implements the Updatable interface with relationships to languages.

*complexity: low | 171 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates all film properties including title, description, release year, languages, rental details, rating, and special features from another FilmEntity instance. |
| `equals` | Compares FilmEntity instances based on all significant fields including filmId, title, description, release year, languages, rental info, rating, and special features. |
| `hashCode` | Generates hash code based on all significant fields for use in collections. |

#### FilmTextEntity.java

`src/main/java/com/example/app/services/catalog/domain/entity/FilmTextEntity.java`

JPA entity representing searchable film text data (title and description) for full-text search functionality. Implements the Updatable interface.

*complexity: low | 62 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates the film title and description from another FilmTextEntity instance. |
| `equals` | Compares FilmTextEntity instances based on filmId, title, and description fields. |
| `hashCode` | Generates hash code based on filmId, title, and description fields. |

#### CustomerEntity.java

`src/main/java/com/example/app/services/customer/domain/entity/CustomerEntity.java`

JPA entity representing a customer with embedded full name, relationships to store, address, and authority entities. Implements the Updatable interface with comprehensive audit fields.

*complexity: low | 126 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates all customer properties including store ID, full name, address ID, active status, authority ID, create date, and last update timestamp from another CustomerEntity instance. |
| `equals` | Compares CustomerEntity instances based on customerId, storeId, fullName, addressId, active status, authorityId, createDate, and lastUpdate fields. |
| `hashCode` | Generates hash code based on all significant customer fields. |

#### AddressEntity.java

`src/main/java/com/example/app/services/location/domain/entity/AddressEntity.java`

JPA entity representing a physical address with street, district, city, and contact information. Implements the Updatable interface with relationship to CityEntity.

*complexity: low | 122 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates all address fields including street address, district, city ID, postal code, and phone from another AddressEntity instance. |
| `equals` | Compares AddressEntity instances based on addressId, address, address2, district, cityId, postalCode, phone, and lastUpdate fields. |
| `hashCode` | Generates hash code based on address fields excluding the commented-out location geometry field. |

#### CityEntity.java

`src/main/java/com/example/app/services/location/domain/entity/CityEntity.java`

JPA entity representing a city in the Sakila database. Maps to the 'city' table and maintains a many-to-one relationship with CountryEntity. Implements Updatable interface to support partial updates of city name and country reference.

*complexity: low | 84 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates the city name, country reference, and last update timestamp from another CityEntity instance. |

#### CountryEntity.java

`src/main/java/com/example/app/services/location/domain/entity/CountryEntity.java`

JPA entity representing a country in the Sakila database. Maps to the 'country' table with a Country enum as the primary key. Implements Updatable interface to support updates of country name and timestamp.

*complexity: low | 68 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates the country name and last update timestamp from another CountryEntity instance. |

#### LanguageEntity.java

`src/main/java/com/example/app/services/location/domain/entity/LanguageEntity.java`

JPA entity representing a language in the Sakila database. Maps to the 'language' table with a Language enum as the primary key. Implements Updatable interface to support updates of language name and timestamp.

*complexity: low | 68 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates the language name and last update timestamp from another LanguageEntity instance. |

#### PaymentEntity.java

`src/main/java/com/example/app/services/payment/domain/entity/PaymentEntity.java`

JPA entity representing a payment transaction in the Sakila database. Maps to the 'payment' table and maintains many-to-one relationships with CustomerEntity, StaffEntity, and optionally RentalEntity. Implements Updatable interface for partial updates.

*complexity: low | 118 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates all payment fields including customer, staff, rental references, amount, payment date, and timestamp from another PaymentEntity instance. |

#### RentalEntity.java

`src/main/java/com/example/app/services/rental/domain/entity/RentalEntity.java`

JPA entity representing a rental transaction in the Sakila database. Maps to the 'rental' table and maintains many-to-one relationships with InventoryEntity, CustomerEntity, and StaffEntity. Implements Updatable interface for partial updates.

*complexity: low | 120 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates all rental fields including rental date, inventory, customer, return date, staff references, and timestamp from another RentalEntity instance. |

#### StaffEntity.java

`src/main/java/com/example/app/services/staff/domain/entity/StaffEntity.java`

JPA entity representing a staff member in the Sakila database. Maps to the 'staff' table and maintains many-to-one relationships with AddressEntity, StoreEntity, and AuthorityEntity. Uses an embedded FullName component and implements Updatable interface for partial updates.

*complexity: low | 138 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates all staff fields including full name, address, store, active status, username, authority reference, and timestamp from another StaffEntity instance. |

#### InventoryEntity.java

`src/main/java/com/example/app/services/store/domain/entity/InventoryEntity.java`

JPA entity representing an inventory item in the Sakila database. Maps to the 'inventory' table and maintains many-to-one relationships with FilmEntity and StoreEntity. Implements Updatable interface for partial updates.

*complexity: low | 88 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates film ID, store ID, and last update timestamp from another InventoryEntity instance using getter methods. |

#### StoreEntity.java

`src/main/java/com/example/app/services/store/domain/entity/StoreEntity.java`

JPA entity representing a store location in the Sakila database. Maps to the 'store' table and maintains many-to-one relationships with StaffEntity (manager) and AddressEntity. Implements Updatable interface for partial updates.

*complexity: low | 89 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `update` | Updates manager staff ID, address ID, and last update timestamp from another StoreEntity instance. |

### Exception (3 files)

#### GlobalExceptionHandler.java

`src/main/java/com/example/app/common/exception/GlobalExceptionHandler.java`

A centralized exception handler that intercepts exceptions thrown across the application and converts them into appropriate HTTP responses. It extends Spring's ResponseEntityExceptionHandler to provide custom handling for application-specific exceptions.

*complexity: low | 37 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `handleResourceNotFoundException` | Handles ResourceNotFoundException by logging the error, printing the stack trace, and returning a ResponseEntity with RESOURCE_NOT_FOUND error code. |
| `handleResourceNotAvailableException` | Handles ResourceNotAvailableException by logging the error, printing the stack trace, and returning a ResponseEntity with RESOURCE_NOT_AVAILABLE error code. |
| `handleException` | Catches all other unhandled exceptions, logs them with a GENERIC_ERROR code, prints the stack trace, and returns a generic error response. |

#### ResourceNotAvailableException.java

`src/main/java/com/example/app/common/exception/ResourceNotAvailableException.java`

A custom runtime exception thrown when a requested resource exists but is not currently available for use. This is a simple exception class with only a message constructor.

*complexity: low | 7 lines*

#### ResourceNotFoundException.java

`src/main/java/com/example/app/common/exception/ResourceNotFoundException.java`

A custom runtime exception thrown when a requested resource cannot be found in the system. This is a simple exception class with only a message constructor.

*complexity: low | 7 lines*

### Filter (1 files)

#### MdcLoggingFilter.java

`src/main/java/com/example/app/common/filter/MdcLoggingFilter.java`

A servlet filter that manages Mapped Diagnostic Context (MDC) for distributed tracing and logging. It extracts or generates a unique request ID for each HTTP request and stores it in the MDC for correlation across log statements.

*complexity: low | 21 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `doFilter` | Extracts the X-Request-ID header from the incoming request, or generates a new UUID if not present, stores it in the MDC under 'request_id', processes the request through the filter chain, and clears the MDC in the finally block. |

### Mapper (13 files)

#### DoMapping.java

`src/main/java/com/example/app/common/domain/mapper/DoMapping.java`

A custom MapStruct qualifier annotation used to distinguish between multiple mapping methods with the same signature. This annotation is applied to methods to enable qualified method selection during code generation.

*complexity: low | 14 lines*

#### FullNameMapper.java

`src/main/java/com/example/app/common/domain/mapper/FullNameMapper.java`

A MapStruct mapper that converts two separate string parameters (firstName and lastName) into a FullName entity object. This mapper handles the composition of name components into a single value object.

*complexity: low | 9 lines*

#### GenericMapper.java

`src/main/java/com/example/app/common/domain/mapper/GenericMapper.java`

A generic interface defining the contract for bidirectional entity-to-DTO mapping operations. It provides standard methods for converting between entities and DTOs, including support for collections and paginated results.

*complexity: low | 17 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToDto` | Converts a single entity to its corresponding DTO representation. |
| `mapToEntity` | Converts a single DTO to its corresponding entity representation. |
| `mapToDtoList` | Converts a list of entities to a list of DTOs. |
| `mapToDtoList` | Converts a paginated result of entities to a list of DTOs. |
| `mapToEntityList` | Converts a list of DTOs to a list of entities. |

#### ActorMapper.java

`src/main/java/com/example/app/services/catalog/domain/mapper/ActorMapper.java`

A MapStruct mapper for converting between ActorEntity and ActorDto.Actor objects. It handles mapping of actor identifiers and nested FullName components, with automatic timestamp management for entity creation.

*complexity: low | 24 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToDto` | Converts an ActorEntity to ActorDto.Actor, preserving actor ID and mapping nested FullName fields. |
| `mapToEntity` | Converts an ActorDto.ActorRequest to ActorEntity, composing FullName from firstName/lastName and setting lastUpdate to current time. |

#### FilmMapper.java

`src/main/java/com/example/app/services/catalog/domain/mapper/FilmMapper.java`

A MapStruct mapper for converting between FilmEntity and FilmDto.Film objects. It handles film data mapping while explicitly ignoring language relationship fields that require separate loading.

*complexity: low | 23 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToDto` | Converts a FilmEntity to FilmDto.Film, excluding language relationship fields. |
| `mapToEntity` | Converts a FilmDto.FilmRequest to FilmEntity, setting lastUpdate to current time and ignoring language relationships. |

#### CustomerMapper.java

`src/main/java/com/example/app/services/customer/domain/mapper/CustomerMapper.java`

A MapStruct mapper for converting between CustomerEntity and CustomerDto.Customer objects. It handles customer data mapping including nested FullName composition and ignores relationship fields for store, address, and authority.

*complexity: low | 28 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToDto` | Converts a CustomerEntity to CustomerDto.Customer, excluding relationship fields. |
| `mapToEntity` | Converts a CustomerDto.CustomerRequest to CustomerEntity, composing FullName from firstName/lastName and setting timestamps. |

#### AddressMapper.java

`src/main/java/com/example/app/services/location/domain/mapper/AddressMapper.java`

A MapStruct mapper for converting between AddressEntity and AddressDto.Address objects. It handles address data mapping while ignoring the city relationship field.

*complexity: low | 21 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToDto` | Converts an AddressEntity to AddressDto.Address, excluding the city relationship. |
| `mapToEntity` | Converts an AddressDto.AddressRequest to AddressEntity, setting lastUpdate to current time and ignoring city relationship. |

#### CityMapper.java

`src/main/java/com/example/app/services/location/domain/mapper/CityMapper.java`

A MapStruct mapper for converting from CityDto.CityRequest to CityEntity. It handles city data mapping while ignoring the country relationship field and auto-generating the city ID.

*complexity: low | 17 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToEntity` | Converts a CityDto.CityRequest to CityEntity, setting lastUpdate to current time and ignoring country relationship. |

#### PaymentMapper.java

`src/main/java/com/example/app/services/payment/domain/mapper/PaymentMapper.java`

A MapStruct mapper for converting from PaymentDto.PaymentRequest to PaymentEntity. It handles payment data mapping while ignoring multiple relationship fields for customer, staff, and rental.

*complexity: low | 19 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToEntity` | Converts a PaymentDto.PaymentRequest to PaymentEntity, setting lastUpdate to current time and ignoring relationship fields. |

#### RentalMapper.java

`src/main/java/com/example/app/services/rental/domain/mapper/RentalMapper.java`

A MapStruct mapper for converting between RentalEntity and RentalDto.Rental objects with multiple specialized mapping methods. It uses the @DoMapping qualifier to distinguish between different entity creation scenarios and handles relationship field exclusion.

*complexity: low | 43 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToDto` | Converts a RentalEntity to RentalDto.Rental, excluding relationship fields for inventory, customer, and staff. |
| `mapToEntity` | Converts a RentalDto.Rental to RentalEntity using the @DoMapping qualifier, setting lastUpdate to current time. |
| `mapToEntity` | Converts a RentalDto.RentalUpdateRequest to RentalEntity for update operations, excluding relationship fields. |
| `mapToRentEntity` | Specialized mapping for rental creation that ignores returnDate, allowing it to be set separately. |
| `mapToEntityList` | Converts a list of RentalDto.Rental to RentalEntity list using the @DoMapping qualifier. |

#### StaffMapper.java

`src/main/java/com/example/app/services/staff/domain/mapper/StaffMapper.java`

A MapStruct mapper for converting between StaffEntity and StaffDto.Staff objects. It handles staff data mapping including nested FullName composition and ignores relationship fields for address, store, and authority.

*complexity: low | 27 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToDto` | Converts a StaffEntity to StaffDto.Staff, excluding relationship fields. |
| `mapToEntity` | Converts a StaffDto.StaffRequest to StaffEntity, composing FullName from firstName/lastName and setting lastUpdate to current time. |

#### InventoryMapper.java

`src/main/java/com/example/app/services/store/domain/mapper/InventoryMapper.java`

A MapStruct mapper for converting from InventoryEntity to InventoryDto.Inventory. It handles inventory data mapping while ignoring relationship fields for film and store.

*complexity: low | 15 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToDto` | Converts an InventoryEntity to InventoryDto.Inventory, excluding relationship fields for film and store. |

#### StoreMapper.java

`src/main/java/com/example/app/services/store/domain/mapper/StoreMapper.java`

A MapStruct mapper interface that converts between StoreDto.Store and StoreEntity, and provides a specialized mapping from StoreDto.StoreRequest to StoreEntity. It extends GenericMapper to inherit common mapping functionality and uses MapStruct annotations to handle field transformations and exclusions.

*complexity: low | 18 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `mapToEntity` | Converts a StoreRequest DTO to a StoreEntity, automatically setting the lastUpdate timestamp to the current time and ignoring storeId, staffByManagerStaffId, and addressByAddressId fields to prevent unintended overwrites. |

### Other (2 files)

#### UserRole.java

`src/main/java/com/example/app/services/auth/domain/vo/UserRole.java`

An enum representing user roles in the system that implements Spring Security's GrantedAuthority interface. It defines four role levels (READ, WRITE, MANAGE, ADMIN) and provides a static map for efficient role lookup by authority string.

*complexity: low | 31 lines | confidence: 0.0%*

| Method | What it does |
|---|---|
| `getAuthority` | Returns the authority string representation of the role (inherited from GrantedAuthority interface). |

#### RentalStatus.java

`src/main/java/com/example/app/services/rental/domain/vo/RentalStatus.java`

A simple enum representing the two possible states of a rental: RENTED or RETURNED. It serves as a value object for tracking rental lifecycle status.

*complexity: low | 6 lines*

### Repository (50 files)

#### AuthorityRepository.java

`src/main/java/com/example/app/services/auth/repository/AuthorityRepository.java`

Spring Data JPA repository interface for AuthorityEntity. Provides standard CRUD operations and a custom query method to find authority records by email address.

*complexity: low | 10 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAuthorityEntityByEmail` | Retrieves an AuthorityEntity by the user's email address using Spring Data JPA's derived query method. |

#### ActorRepository.java

`src/main/java/com/example/app/services/catalog/repository/ActorRepository.java`

Spring Data JPA repository interface for ActorEntity. Extends both JpaRepository for standard operations and CustomActorRepository for complex custom queries. Provides a derived query method for searching actors by first or last name.

*complexity: low | 13 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findActorEntitiesByFullNameFirstNameContainsOrFullNameLastNameContains` | Searches for actors whose first name or last name contains the specified search strings, navigating through the embedded FullName object. |

#### CategoryRepository.java

`src/main/java/com/example/app/services/catalog/repository/CategoryRepository.java`

Spring Data JPA repository interface for CategoryEntity. Extends both JpaRepository for standard CRUD operations and CustomCategoryRepository for potential custom queries.

*complexity: low | 10 lines*

#### FilmActorRepository.java

`src/main/java/com/example/app/services/catalog/repository/FilmActorRepository.java`

Spring Data JPA repository interface for FilmActor entities, combining standard CRUD operations with custom query methods. Manages the many-to-many relationship between films and actors.

*complexity: low | 10 lines*

#### FilmCategoryRepository.java

`src/main/java/com/example/app/services/catalog/repository/FilmCategoryRepository.java`

Spring Data JPA repository interface for FilmCategory entities, providing standard CRUD operations and custom query capabilities. Manages the many-to-many relationship between films and categories.

*complexity: low | 10 lines*

#### FilmRepository.java

`src/main/java/com/example/app/services/catalog/repository/FilmRepository.java`

Spring Data JPA repository interface for Film entities, providing standard CRUD operations, custom query methods, and a derived query method for rental rate projection.

*complexity: low | 12 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findRentalRateByFilmId` | Retrieves only the rental rate for a specific film using Spring Data JPA projection to optimize the query. |

#### FilmTextRepository.java

`src/main/java/com/example/app/services/catalog/repository/FilmTextRepository.java`

Spring Data JPA repository interface for FilmText entities, providing standard CRUD operations and extension points for custom full-text search queries.

*complexity: low | 10 lines*

#### CustomActorRepository.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomActorRepository.java`

Custom repository interface defining complex query methods for actor-related operations. Includes methods for retrieving actor details, managing actor-film associations, and filtering films by various criteria.

*complexity: low | 25 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllActorDetailsList` | Retrieves a list of all actors with their detailed information including associated films. |
| `findActorDetailsById` | Retrieves detailed information for a specific actor by ID, including their film information. |
| `findAllActorFilmListByIdWithCondition` | Retrieves a paginated list of films for a specific actor, filtered by category, release year, and rating criteria. |
| `findActorFilmById` | Retrieves a specific film associated with a specific actor. |
| `findActorFilmDetailsById` | Retrieves detailed information about a specific film associated with a specific actor. |
| `addActorFilm` | Creates an association between an actor and a film, returning the film details after insertion. |
| `removeActorFilm` | Removes the association between an actor and a film. |

#### CustomActorRepositoryImpl.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomActorRepositoryImpl.java`

Implementation of CustomActorRepository using QueryDSL and Blaze-Persistence for complex queries. Provides optimized queries for actor details with film aggregation, film filtering, and actor-film relationship management.

*complexity: low | 141 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllActorDetailsList` | Retrieves all actors with their film information concatenated using GROUP_CONCAT via Blaze-Persistence. |
| `findActorDetailsById` | Retrieves a single actor's details with aggregated film titles using GROUP_CONCAT. |
| `findActorDetail` | Private helper method that constructs a Blaze-Persistence query to fetch actor details with film information aggregated via GROUP_CONCAT. |
| `findAllActorFilmListByIdWithCondition` | Retrieves a paginated and filtered list of films for a specific actor based on category, release year, and rating. |
| `findActorFilmById` | Retrieves a specific film associated with an actor by their IDs. |
| `findActorFilm` | Private helper method that constructs a QueryDSL query for retrieving actor films with optional filtering and pagination. |
| `findActorFilmDetailsById` | Retrieves detailed film information including aggregated actor names for a specific actor-film combination. |
| `addActorFilm` | Inserts a new actor-film association into the film_actor table and returns the associated film details. |
| `removeActorFilm` | Deletes the association between an actor and a film from the film_actor table. |

#### CustomCategoryRepository.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomCategoryRepository.java`

Empty custom repository interface for CategoryEntity. Currently defines no custom query methods but provides extension point for future custom category queries.

*complexity: low | 4 lines*

#### CustomCategoryRepositoryImpl.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomCategoryRepositoryImpl.java`

Empty implementation of CustomCategoryRepository. Currently contains no custom query logic but provides the structure for future category-specific queries.

*complexity: low | 9 lines*

#### CustomFilmActorRepository.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomFilmActorRepository.java`

Empty custom repository interface for FilmActorEntity. Currently defines no custom query methods but provides extension point for future film-actor relationship queries.

*complexity: low | 4 lines*

#### CustomFilmActorRepositoryImpl.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomFilmActorRepositoryImpl.java`

Empty implementation of CustomFilmActorRepository. Currently contains no custom query logic but provides the structure for future film-actor relationship queries.

*complexity: low | 9 lines*

#### CustomFilmCategoryRepository.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomFilmCategoryRepository.java`

Empty custom repository interface for FilmCategoryEntity. Currently defines no custom query methods but provides extension point for future film-category relationship queries.

*complexity: low | 4 lines*

#### CustomFilmCategoryRepositoryImpl.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomFilmCategoryRepositoryImpl.java`

Empty implementation of CustomFilmCategoryRepository. Currently contains no custom query logic but provides the structure for future film-category relationship queries.

*complexity: low | 9 lines*

#### CustomFilmRepository.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomFilmRepository.java`

Custom repository interface defining complex query methods for film-related operations. Includes methods for retrieving films with filtering, pagination, film details with aggregated data, and managing film-actor associations.

*complexity: low | 23 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllFilmList` | Retrieves a paginated list of all films without any filtering. |
| `findAllFilmListWithFilter` | Retrieves a paginated list of films filtered by category, release year, and rating criteria. |
| `findAllFilmActorListById` | Retrieves a paginated list of actors associated with a specific film. |
| `findFilmActorById` | Retrieves a specific actor associated with a specific film. |
| `findAllFilmListDetail` | Retrieves detailed information for all films including aggregated actor information. |
| `findFilmDetailsById` | Retrieves detailed information for a specific film including aggregated actor information. |

#### CustomFilmRepositoryImpl.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomFilmRepositoryImpl.java`

Custom repository implementation providing complex query operations for Film entities. Uses QueryDSL and Blaze-Persistence to build dynamic queries with filtering, pagination, and aggregation capabilities for films, film actors, and detailed film information.

*complexity: low | 126 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllFilmList` | Retrieves a paginated list of all films using QueryDSL and maps them to DTOs. |
| `findAllFilmListWithFilter` | Retrieves a paginated list of films filtered by category, release year, and rating using inner join with film category table. |
| `findAllFilmActorListById` | Retrieves a paginated list of actors associated with a specific film by joining film, film_actor, and actor tables. |
| `findFilmActorById` | Retrieves a specific actor associated with a specific film by their IDs. |
| `findAllFilmListDetail` | Retrieves detailed information for all films including aggregated actor names using Blaze-Persistence's groupConcat function. |
| `findFilmDetailsById` | Retrieves detailed information for a specific film including category, rating, and concatenated actor names. |

#### CustomFilmTextRepository.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomFilmTextRepository.java`

Empty custom repository interface for FilmText entities. Serves as an extension point for future custom query methods related to film text search functionality.

*complexity: low | 4 lines*

#### CustomFilmTextRepositoryImpl.java

`src/main/java/com/example/app/services/catalog/repository/custom/CustomFilmTextRepositoryImpl.java`

Empty custom repository implementation for FilmText entities. Provides no custom query logic at present but follows the repository pattern structure.

*complexity: low | 9 lines*

#### RentalRateProjection.java

`src/main/java/com/example/app/services/catalog/repository/custom/RentalRateProjection.java`

Spring Data JPA projection interface for retrieving only the rental rate field from Film entities. Used for optimized queries that need only rental rate information.

*complexity: low | 7 lines*

#### CustomerRepository.java

`src/main/java/com/example/app/services/customer/repository/CustomerRepository.java`

Spring Data JPA repository interface for Customer entities, combining standard CRUD operations with custom query methods for detailed customer information and related payment/rental data.

*complexity: low | 10 lines*

#### CustomCustomerRepository.java

`src/main/java/com/example/app/services/customer/repository/custom/CustomCustomerRepository.java`

Custom repository interface defining complex query methods for Customer entities. Declares methods for retrieving customer details, payments, and rentals with various filtering conditions.

*complexity: low | 20 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllCustomerDetailsList` | Retrieves detailed information for all customers including address and location data. |
| `findCustomerDetailsById` | Retrieves detailed information for a specific customer by ID. |
| `findAllCustomerPaymentListByIdWithCondition` | Retrieves all payments for a customer filtered by an optional date range. |
| `findAllCustomerRentalListByIdWithCondition` | Retrieves all rentals for a customer filtered by rental status and optional date range. |

#### CustomCustomerRepositoryImpl.java

`src/main/java/com/example/app/services/customer/repository/custom/CustomCustomerRepositoryImpl.java`

Custom repository implementation providing complex query operations for Customer entities. Uses QueryDSL to build queries that join customer data with addresses, cities, payments, and rentals, with support for filtering and conditional logic.

*complexity: low | 101 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllCustomerDetailsList` | Retrieves detailed customer information by joining customer, address, and city tables. |
| `findCustomerDetailsById` | Retrieves detailed information for a specific customer including address and city data. |
| `findAllCustomerPaymentListByIdWithCondition` | Retrieves customer payments filtered by optional start and end dates, converting LocalDate to LocalDateTime for comparison. |
| `findAllCustomerRentalListByIdWithCondition` | Retrieves customer rentals filtered by rental status (returned vs. not returned) and optional date range. |

#### AddressRepository.java

`src/main/java/com/example/app/services/location/repository/AddressRepository.java`

Spring Data JPA repository interface for Address entities, providing standard CRUD operations and extension points for custom address-related queries.

*complexity: low | 10 lines*

#### CityRepository.java

`src/main/java/com/example/app/services/location/repository/CityRepository.java`

Spring Data JPA repository interface for CityEntity. Extends JpaRepository for standard CRUD operations and CustomCityRepository for custom query methods.

*complexity: low | 10 lines*

#### CountryRepository.java

`src/main/java/com/example/app/services/location/repository/CountryRepository.java`

Spring Data JPA repository interface for CountryEntity. Extends JpaRepository for standard CRUD operations and CustomCountryRepository for custom query methods.

*complexity: low | 10 lines*

#### LanguageRepository.java

`src/main/java/com/example/app/services/location/repository/LanguageRepository.java`

Spring Data JPA repository interface for LanguageEntity. Extends JpaRepository for standard CRUD operations and CustomLanguageRepository for custom query methods.

*complexity: low | 10 lines*

#### CustomAddressRepository.java

`src/main/java/com/example/app/services/location/repository/custom/CustomAddressRepository.java`

Custom repository interface defining specialized query methods for address data. Declares methods to retrieve address details as DTOs rather than entities.

*complexity: low | 12 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllAddressDetailsList` | Retrieves a list of all addresses with their full details as DTOs. |
| `findAddressDetailsById` | Finds a single address by ID and returns it as a DTO with full details. |

#### CustomAddressRepositoryImpl.java

`src/main/java/com/example/app/services/location/repository/custom/CustomAddressRepositoryImpl.java`

Implementation of CustomAddressRepository that provides custom query logic for address data. Currently contains stub implementations returning null or empty results.

*complexity: low | 22 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllAddressDetailsList` | Stub implementation that currently returns null instead of address details. |
| `findAddressDetailsById` | Stub implementation that currently returns an empty Optional instead of address details. |

#### CustomCityRepository.java

`src/main/java/com/example/app/services/location/repository/custom/CustomCityRepository.java`

Custom repository interface for CityEntity. Currently empty, serving as a placeholder for future custom query methods.

*complexity: low | 4 lines*

#### CustomCityRepositoryImpl.java

`src/main/java/com/example/app/services/location/repository/custom/CustomCityRepositoryImpl.java`

Implementation of CustomCityRepository. Currently empty with no custom query logic implemented.

*complexity: low | 9 lines*

#### CustomCountryRepository.java

`src/main/java/com/example/app/services/location/repository/custom/CustomCountryRepository.java`

Custom repository interface for CountryEntity. Currently empty, serving as a placeholder for future custom query methods.

*complexity: low | 4 lines*

#### CustomCountryRepositoryImpl.java

`src/main/java/com/example/app/services/location/repository/custom/CustomCountryRepositoryImpl.java`

Implementation of CustomCountryRepository. Currently empty with no custom query logic implemented.

*complexity: low | 9 lines*

#### CustomLanguageRepository.java

`src/main/java/com/example/app/services/location/repository/custom/CustomLanguageRepository.java`

Custom repository interface for LanguageEntity. Currently empty, serving as a placeholder for future custom query methods.

*complexity: low | 4 lines*

#### CustomLanguageRepositoryImpl.java

`src/main/java/com/example/app/services/location/repository/custom/CustomLanguageRepositoryImpl.java`

Implementation of CustomLanguageRepository. Currently empty with no custom query logic implemented.

*complexity: low | 9 lines*

#### PaymentRepository.java

`src/main/java/com/example/app/services/payment/repository/PaymentRepository.java`

Spring Data JPA repository interface for PaymentEntity. Extends JpaRepository for standard CRUD operations and CustomPaymentRepository for custom query implementations.

*complexity: low | 10 lines*

#### CustomPaymentRepository.java

`src/main/java/com/example/app/services/payment/repository/custom/CustomPaymentRepository.java`

Custom repository interface defining specialized query methods for payment data and sales reporting. Includes methods for payment details retrieval and sales calculations by category and store.

*complexity: low | 18 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllPaymentDetailsList` | Retrieves a list of all payments with their full details as DTOs. |
| `findPaymentDetailsById` | Finds a single payment by ID and returns it as a DTO with full details. |
| `calculateSalesByCategory` | Calculates and aggregates sales data grouped by category for reporting purposes. |
| `calculateSalesByStore` | Calculates and aggregates sales data grouped by store for reporting purposes. |

#### CustomPaymentRepositoryImpl.java

`src/main/java/com/example/app/services/payment/repository/custom/CustomPaymentRepositoryImpl.java`

Custom repository implementation for payment-related queries using QueryDSL. Provides complex aggregation queries for calculating sales by category and store, joining across multiple domain entities including payments, rentals, inventory, films, and locations.

*complexity: low | 98 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `calculateSalesByCategory` | Calculates total sales grouped by film category by joining payment, rental, inventory, film, and film category entities, returning results ordered by total sales descending. |
| `calculateSalesByStore` | Calculates total sales grouped by store, including store location, manager name, and total sales amount by joining payment, rental, inventory, store, address, city, and staff entities. |
| `replaceCountryIdToCountry` | Replaces country ID with country name in the store string representation using the Country utility. |

#### RentalRepository.java

`src/main/java/com/example/app/services/rental/repository/RentalRepository.java`

Spring Data JPA repository interface for RentalEntity. Extends JpaRepository for standard CRUD operations and CustomRentalRepository for custom query implementations.

*complexity: low | 10 lines*

#### CustomRentalRepository.java

`src/main/java/com/example/app/services/rental/repository/custom/CustomRentalRepository.java`

Custom repository interface for rental-specific queries. Defines a method to find currently rented DVD rentals by customer and inventory.

*complexity: low | 7 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findRentedDvdRentalId` | Finds a rental entity for a specific customer and inventory item that has not yet been returned. |

#### CustomRentalRepositoryImpl.java

`src/main/java/com/example/app/services/rental/repository/custom/CustomRentalRepositoryImpl.java`

Custom repository implementation for rental queries using QueryDSL. Implements logic to find currently rented (unreturned) DVDs for a specific customer and inventory item.

*complexity: low | 25 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findRentedDvdRentalId` | Queries for a rental where the customer ID and inventory ID match and the return date is null (indicating the DVD is still rented out), returning the first matching result. |

#### StaffRepository.java

`src/main/java/com/example/app/services/staff/repository/StaffRepository.java`

Spring Data JPA repository interface for StaffEntity. Extends JpaRepository for standard CRUD operations and CustomStaffRepository for custom query implementations.

*complexity: low | 10 lines*

#### CustomStaffRepository.java

`src/main/java/com/example/app/services/staff/repository/custom/CustomStaffRepository.java`

Custom repository interface for staff-specific queries. Defines methods to retrieve detailed staff information including address and location data.

*complexity: low | 12 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllStaffDetailsList` | Retrieves a list of all staff members with their detailed information including address and location. |
| `findStaffDetailsById` | Retrieves detailed information for a specific staff member by ID, including address and location data. |

#### CustomStaffRepositoryImpl.java

`src/main/java/com/example/app/services/staff/repository/custom/CustomStaffRepositoryImpl.java`

Custom repository implementation for staff queries using QueryDSL. Provides detailed staff information by joining staff, address, and city entities to construct comprehensive staff details DTOs.

*complexity: low | 57 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllStaffDetailsList` | Retrieves all staff details by executing the findStaffDetail query without filtering by ID. |
| `findStaffDetailsById` | Retrieves staff details for a specific staff ID by executing the findStaffDetail query with ID filter and returning the first result. |
| `findStaffDetail` | Constructs a QueryDSL query that joins staff, address, and city entities, projecting results into StaffDetailsDto.StaffDetails with optional ID filtering. |

#### InventoryRepository.java

`src/main/java/com/example/app/services/store/repository/InventoryRepository.java`

Spring Data JPA repository interface for managing InventoryEntity persistence operations. Extends JpaRepository for standard CRUD operations and CustomInventoryRepository for custom query implementations. Provides query methods to find inventory items by film and store.

*complexity: low | 15 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllByFilmId` | Retrieves all inventory records associated with a specific film ID. |
| `findAllByStoreIdAndFilmId` | Retrieves all inventory records for a specific film at a specific store location. |

#### StoreRepository.java

`src/main/java/com/example/app/services/store/repository/StoreRepository.java`

Spring Data JPA repository interface for managing StoreEntity persistence operations. Extends JpaRepository for standard CRUD operations and CustomStoreRepository for custom query implementations. Relies entirely on inherited methods without defining additional query methods.

*complexity: low | 10 lines*

#### CustomInventoryRepository.java

`src/main/java/com/example/app/services/store/repository/custom/CustomInventoryRepository.java`

Custom repository interface for inventory-specific queries. Currently empty with no custom methods defined.

*complexity: low | 4 lines*

#### CustomInventoryRepositoryImpl.java

`src/main/java/com/example/app/services/store/repository/custom/CustomInventoryRepositoryImpl.java`

Custom repository implementation for inventory queries. Currently empty with no implemented methods or logic.

*complexity: low | 9 lines*

#### CustomStoreRepository.java

`src/main/java/com/example/app/services/store/repository/custom/CustomStoreRepository.java`

Custom repository interface for store-specific queries. Defines methods to retrieve detailed store information and staff associated with stores.

*complexity: low | 17 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllStoreDetailsList` | Retrieves a list of all stores with their detailed information including location, manager, and address. |
| `findStoreDetailsById` | Retrieves detailed information for a specific store by ID. |
| `findAllStoreStaffList` | Retrieves all staff members associated with a specific store. |
| `findStoreStaffById` | Retrieves a specific staff member by ID within a specific store. |

#### CustomStoreRepositoryImpl.java

`src/main/java/com/example/app/services/store/repository/custom/CustomStoreRepositoryImpl.java`

Custom repository implementation for store queries using QueryDSL. Provides complex queries for store details and staff information by joining store, staff, address, and city entities, with post-processing to replace country IDs with country names.

*complexity: low | 101 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `findAllStoreDetailsList` | Retrieves all store details and applies country ID to country name replacement on the results. |
| `findStoreDetailsById` | Retrieves store details for a specific store ID and applies country ID to country name replacement on the result. |
| `findStoreDetail` | Constructs a QueryDSL query joining store, staff, address, and city entities to project store details with optional ID filtering. |
| `findAllStoreStaffList` | Retrieves all staff members for a specific store by executing the findStoreStaff query without staff ID filter. |
| `findStoreStaffById` | Retrieves a specific staff member within a store by executing the findStoreStaff query with both store and staff ID filters. |
| `findStoreStaff` | Constructs a QueryDSL query joining staff and store entities, filtering by store ID with optional staff ID filtering. |
| `replaceCountryIdToCountry` | Replaces country IDs with country names in both the store and address fields of the result DTO. |

### Security (4 files)

#### JwtAuthenticationFilter.java

`src/main/java/com/example/app/common/security/JwtAuthenticationFilter.java`

A Spring Security filter that intercepts HTTP requests to extract and validate JWT tokens from the Authorization header. It extends OncePerRequestFilter to ensure single execution per request and delegates authentication to the AuthenticationManager.

*complexity: low | 37 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `doFilterInternal` | Extracts the Bearer token from the Authorization header, creates a JwtAuthenticationToken, authenticates it via the AuthenticationManager, and sets the authentication in the SecurityContext before continuing the filter chain. |
| `shouldNotFilter` | Determines whether the filter should be skipped for a given request; returns true for the /login endpoint to allow unauthenticated access. |

#### JwtAuthenticationProvider.java

`src/main/java/com/example/app/common/security/JwtAuthenticationProvider.java`

A Spring Security AuthenticationProvider implementation that validates JWT tokens by decoding them and extracting user claims. It converts the token claims into a fully authenticated JwtAuthenticationToken with email and authorities.

*complexity: low | 42 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `authenticate` | Decodes the JWT token from the JwtAuthenticationToken, extracts email and authorities claims, converts authorities to UserRole GrantedAuthority objects, and returns a fully authenticated token. |
| `supports` | Indicates that this provider supports JwtAuthenticationToken authentication objects. |

#### JwtAuthenticationToken.java

`src/main/java/com/example/app/common/security/JwtAuthenticationToken.java`

A custom Spring Security Authentication token that represents JWT-based authentication. It extends AbstractAuthenticationToken and holds the JWT access token and user email, supporting both unauthenticated (token-only) and authenticated (with email and authorities) states.

*complexity: low | 36 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getCredentials` | Returns the JWT access token as the credentials for this authentication. |
| `getPrincipal` | Returns the user's email address as the principal for this authentication. |

#### JwtTokenProvider.java

`src/main/java/com/example/app/common/security/JwtTokenProvider.java`

A utility component responsible for creating and decoding JWT tokens using the JJWT library. It generates tokens with user email and authorities claims, and validates/parses incoming tokens using a configurable HMAC signing key.

*complexity: low | 48 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `init` | Initializes the HMAC SecretKey from the configured signing key string after bean construction. |
| `createToken` | Creates a JWT token containing the user's email and authorities as claims, sets the issued-at timestamp to the current time in Asia/Seoul timezone, and signs it with the HMAC key. |
| `decodeToken` | Parses and validates a JWT token string, returning the claims payload if the signature is valid. |

### Serializer (2 files)

#### NullToEmptyStringSerializer.java

`src/main/java/com/example/app/common/domain/serializer/NullToEmptyStringSerializer.java`

Custom Jackson serializer that converts null values to empty strings in JSON output. This serializer extends StdSerializer and overrides the serialize methods to write empty strings instead of null values, providing a consistent representation for null fields in API responses.

*complexity: low | 52 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `serialize` | Serializes any object value as an empty string in JSON, regardless of the actual value. |
| `serializeWithType` | Serializes with type information, writing an empty string while preserving type metadata in the JSON output. |
| `getSchema` | Returns a JSON schema node describing the serialized output as an empty string. |

#### LocalDateYearSerializer.java

`src/main/java/com/example/app/services/catalog/domain/serializer/LocalDateYearSerializer.java`

Custom Jackson serializer for LocalDate that formats dates as year values (or custom format) instead of standard ISO date format. Extends LocalDateSerializer and provides flexible serialization supporting timestamp, array, and string representations based on configuration.

*complexity: low | 68 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `serialize` | Serializes a LocalDate as either a year integer, epoch day number, array, or formatted string depending on the configured shape and timestamp settings. |
| `serializeWithType` | Serializes LocalDate with type information, writing the appropriate representation (array, number, or string) while preserving type metadata. |
| `withFormat` | Creates a new instance of LocalDateYearSerializer with updated format configuration, supporting fluent builder pattern. |
| `_serializeAsArrayContents` | Helper method that writes the year component of a LocalDate when serializing as an array. |

### Service (20 files)

#### JpaUserDetailsService.java

`src/main/java/com/example/app/services/auth/service/JpaUserDetailsService.java`

Implements Spring Security's UserDetailsService to load user authentication details from the database. Provides user lookup by email and password validation for authentication purposes.

*complexity: low | 38 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `loadUserByUsername` | Loads user details from the database by email (username) and builds a Spring Security UserDetails object with authorities. |
| `findUser` | Validates user credentials by checking if the provided password matches the stored encoded password and returns the UserDetails if valid. |

#### SecurityService.java

`src/main/java/com/example/app/services/auth/service/SecurityService.java`

Provides JWT token authentication services by delegating to Spring Security's AuthenticationManager. Wraps user details and JWT token into a custom authentication token for validation.

*complexity: low | 18 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `authenticateToken` | Creates a JwtAuthenticationToken from the provided user details and JWT string, then authenticates it using the AuthenticationManager. |

#### ActorService.java

`src/main/java/com/example/app/services/catalog/service/ActorService.java`

Service interface defining operations for managing actors and their associated films. Provides methods for CRUD operations, searching, and retrieving actor-film relationships with various filtering options.

*complexity: low | 38 lines*

#### ActorServiceImpl.java

`src/main/java/com/example/app/services/catalog/service/ActorServiceImpl.java`

Implements actor management business logic including CRUD operations, film associations, and search functionality. Integrates Spring caching for performance optimization on frequently accessed actor data.

*complexity: low | 131 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getActor` | Retrieves a single actor by ID with caching support, throwing ResourceNotFoundException if not found. |
| `searchActorList` | Searches for actors by first or last name containing the provided string. |
| `addActorFilm` | Associates a film with an actor by creating a film-actor relationship. |
| `updateActor` | Updates an existing actor's information and refreshes the cache entry. |
| `deleteActor` | Deletes an actor and evicts the corresponding cache entry. |

#### FilmService.java

`src/main/java/com/example/app/services/catalog/service/FilmService.java`

Service interface defining operations for managing films and their associated actors. Provides methods for CRUD operations, filtering, and retrieving film details including rental pricing.

*complexity: low | 34 lines*

#### FilmServiceImpl.java

`src/main/java/com/example/app/services/catalog/service/FilmServiceImpl.java`

Implements film management business logic including CRUD operations, actor associations, and filtering capabilities. Integrates Spring caching for performance optimization and supports dynamic filtering based on provided criteria.

*complexity: low | 116 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getFilmList` | Retrieves a paginated list of films with optional filtering based on the provided condition, using different repository methods depending on whether filters are applied. |
| `getFilm` | Retrieves a single film by ID with caching support, throwing ResourceNotFoundException if not found. |
| `getFilmRentalPrice` | Retrieves the rental rate for a specific film, used for rental pricing calculations. |
| `updateFilm` | Updates an existing film's information and refreshes the cache entry. |
| `deleteFilm` | Deletes a film and evicts the corresponding cache entry. |

#### CustomerService.java

`src/main/java/com/example/app/services/customer/service/CustomerService.java`

Service interface defining operations for managing customers and their associated payments and rentals. Provides methods for CRUD operations and retrieving customer transaction history with filtering options.

*complexity: low | 31 lines*

#### CustomerServiceImpl.java

`src/main/java/com/example/app/services/customer/service/CustomerServiceImpl.java`

Implements customer management business logic including CRUD operations and retrieval of customer payment and rental history. Supports date-based filtering and rental status filtering for transaction queries.

*complexity: low | 92 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getCustomer` | Retrieves a single customer by ID, throwing ResourceNotFoundException if not found. |
| `getCustomerPaymentList` | Retrieves all payments made by a customer within a specified date range. |
| `getCustomerRentalList` | Retrieves all rentals for a customer filtered by rental status and date range. |
| `updateCustomer` | Updates an existing customer's information using the entity's update method. |

#### LocationService.java

`src/main/java/com/example/app/services/location/service/LocationService.java`

Service interface defining operations for managing addresses and cities. Provides methods for CRUD operations on location entities with support for both simple and detailed representations.

*complexity: low | 34 lines*

#### LocationServiceImpl.java

`src/main/java/com/example/app/services/location/service/LocationServiceImpl.java`

Implements location management business logic for addresses and cities. Handles CRUD operations for both entity types using separate repositories and mappers.

*complexity: low | 115 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getAddress` | Retrieves a single address by ID, throwing ResourceNotFoundException if not found. |
| `getAddressDetailsList` | Retrieves a list of all addresses with detailed information including related entities. |
| `updateAddress` | Updates an existing address using the entity's update method. |
| `updateCity` | Updates an existing city using the entity's update method. |

#### PaymentService.java

`src/main/java/com/example/app/services/payment/service/PaymentService.java`

Service interface defining operations for managing payments. Provides methods for CRUD operations and includes a specialized createPayment method that accepts related entities for payment creation.

*complexity: low | 27 lines*

#### PaymentServiceImpl.java

`src/main/java/com/example/app/services/payment/service/PaymentServiceImpl.java`

Implements payment management business logic including CRUD operations. Provides a specialized createPayment method that constructs a complete payment DTO from related entities before persisting.

*complexity: low | 87 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getPayment` | Retrieves a single payment by ID, throwing ResourceNotFoundException if not found. |
| `createPayment` | Creates a new payment by building a complete Payment DTO from the request and related entities, then persisting it. |
| `updatePayment` | Updates an existing payment using the entity's update method. |

#### RentalService.java

`src/main/java/com/example/app/services/rental/service/RentalService.java`

Service interface defining operations for managing DVD rentals. Provides methods for CRUD operations, rental and return workflows, and overdue rental calculations.

*complexity: low | 28 lines*

#### RentalServiceImpl.java

`src/main/java/com/example/app/services/rental/service/RentalServiceImpl.java`

Implements rental management business logic including DVD rental and return workflows. Orchestrates multiple services (store, payment, film, customer, staff) to complete rental transactions and automatically creates associated payments.

*complexity: low | 136 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getRental` | Retrieves a single rental by ID, throwing ResourceNotFoundException if not found. |
| `rentDvd` | Processes a DVD rental by checking inventory availability, creating a rental record, and automatically generating a payment based on the film's rental rate. |
| `returnDvd` | Processes a DVD return by finding the active rental for the customer and inventory, then updating it with the return date. |
| `updateRental` | Updates an existing rental using the entity's update method. |

#### StaffService.java

`src/main/java/com/example/app/services/staff/service/StaffService.java`

Service interface defining operations for managing staff members. Provides methods for CRUD operations with support for both simple and detailed staff representations.

*complexity: low | 24 lines*

#### StaffServiceImpl.java

`src/main/java/com/example/app/services/staff/service/StaffServiceImpl.java`

Implements staff management business logic including CRUD operations. Provides retrieval of both simple and detailed staff information with pagination support.

*complexity: low | 74 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getStaff` | Retrieves a single staff member by ID, throwing ResourceNotFoundException if not found. |
| `getStaffDetailsList` | Retrieves a list of all staff members with detailed information including related entities. |
| `updateStaff` | Updates an existing staff member using the entity's update method. |
| `removeStaff` | Deletes a staff member by ID. |

#### ReportService.java

`src/main/java/com/example/app/services/store/service/ReportService.java`

Service interface defining operations for generating sales reports. Provides methods for calculating sales aggregated by category and by store.

*complexity: low | 13 lines*

#### ReportServiceImpl.java

`src/main/java/com/example/app/services/store/service/ReportServiceImpl.java`

Implements sales reporting business logic by delegating to the PaymentRepository for sales calculations. Provides aggregated sales data grouped by category and store.

*complexity: low | 28 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `reportSalesByCategory` | Generates a sales report aggregated by film category. |
| `reportSalesByStore` | Generates a sales report aggregated by store. |

#### StoreService.java

`src/main/java/com/example/app/services/store/service/StoreService.java`

Service interface defining operations for managing stores, their staff, and inventory. Provides methods for CRUD operations on stores, staff associations, and inventory stock checking.

*complexity: low | 38 lines*

#### StoreServiceImpl.java

`src/main/java/com/example/app/services/store/service/StoreServiceImpl.java`

Implements store management business logic including CRUD operations, staff associations, and inventory checking. Some staff-related methods are defined but not yet implemented (return null or empty).

*complexity: low | 120 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `getStore` | Retrieves a single store by ID, throwing ResourceNotFoundException if not found. |
| `getStoreStaffList` | Retrieves all staff members associated with a specific store. |
| `checkInventoryStock` | Checks available inventory for a specific film at a specific store, used for rental availability verification. |
| `updateStore` | Updates an existing store using the entity's update method. |

### Util (1 files)

#### ExpressionUtils.java

`src/main/java/com/example/app/common/util/ExpressionUtils.java`

A utility class providing helper methods for building QueryDSL boolean expressions used in dynamic query filtering. It offers null-safe methods for creating equality, between, and conditional filter expressions.

*complexity: low | 52 lines | confidence: 100.0%*

| Method | What it does |
|---|---|
| `filterExpression` | Returns the provided expression if the condition is true, otherwise returns null, allowing conditional inclusion of filters in QueryDSL predicates. |
| `filterEquals` | Creates a null-safe equality expression for numeric fields, returning null if the value is null to exclude the filter from the query. |
| `filterEquals` | Creates a null-safe equality expression for enum fields, returning null if the value is null to exclude the filter from the query. |
| `filterBetween` | Creates a range filter expression that handles null start/end values by generating between, greater-or-equal, less-or-equal, or null expressions as appropriate. |
