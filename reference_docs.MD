# Luminate Online Web Development Reference Guide

## Overview

Luminate Online is a comprehensive nonprofit CRM and web platform by Blackbaud that enables organizations to manage constituents, fundraising campaigns, and website content. This guide focuses on web development aspects, particularly working with PageBuilders, dynamic content, and the content management system.

## Table of Contents

1. [Platform Architecture](#platform-architecture)
2. [PageBuilder System](#pagebuilder-system)
3. [Dynamic Tags (S-Tags)](#dynamic-tags-s-tags)
4. [Template Language](#template-language)
5. [Content Management](#content-management)
6. [API Integration](#api-integration)
7. [HTML, CSS, and JavaScript Guidelines](#html-css-and-javascript-guidelines)
8. [Best Practices](#best-practices)
9. [Resources and Documentation](#resources-and-documentation)

## Platform Architecture

### Core Components
- **Luminate Online**: Main CRM and fundraising platform
- **PageBuilder**: Content management system for creating web pages
- **Content Editor (WYSIWYG)**: Visual editor for content creation
- **Template System**: Reusable page templates and wrappers
- **Component System**: Modular content blocks

### Key Features
- Nonprofit-focused CRM with integrated website management
- Dynamic content personalization based on constituent data
- Form building for donations, surveys, and registrations
- Email marketing and automation
- Integration with payment processing
- TeamRaiser for peer-to-peer fundraising
- Mobile-responsive design capabilities

## PageBuilder System

### What are PageBuilders?
PageBuilders are HTML content blocks in Luminate Online that allow developers to:
- Create dynamic web pages
- Embed HTML, CSS, and JavaScript
- Use Luminate-specific dynamic tags
- Build responsive layouts
- Integrate with the broader Luminate ecosystem

### PageBuilder Structure
```
PageBuilder Page
├── Page Wrapper (optional)
├── Content Components
│   ├── HTML Content blocks
│   ├── Dynamic components
│   └── Form elements
└── Footer/Navigation elements
```

### Content Editor Access
PageBuilders can be accessed through:
1. **Content > PageBuilder** in admin navigation
2. **Edit Content** action on existing pages
3. **HTML Content** component in page builders

### Content Editor Features
- **WYSIWYG View**: Visual editing interface
- **Plain Text View**: Direct HTML code editing
- **Component Integration**: Drag-and-drop functionality
- **Preview Mode**: Test content before publishing

## Dynamic Tags (S-Tags)

S-Tags are Luminate Online's dynamic content system that allows personalization and data integration.

### Tag Syntax
S-Tags can be written in two formats:

**Bracket Style (Recommended)**
```html
[[S#:parameter:parameter]]
```

**XML Style**
```html
<convio:session name="#" param="parameter1:parameter2"></convio:session>
```

### Common S-Tag Categories

#### User Data (S1)
Display information about logged-in users:
```html
[[S1:first_name]]     <!-- User's first name -->
[[S1:last_name]]      <!-- User's last name -->
[[S1:email]]          <!-- User's email -->
[[S1:cons_id]]        <!-- Constituent ID -->
[[S1:user_name:friend]] <!-- Username with fallback -->
```

#### Date/Time Tags
```html
[[S9:CalDateTime]]           <!-- Current date/time -->
[[S9:pattern:dd/MM/yyyy]]    <!-- Custom date format -->
[[S20]]                      <!-- Server time -->
```

#### Group Membership (S45)
Check if user belongs to a specific group:
```html
[[S45:1001]]  <!-- Returns TRUE/FALSE for group ID 1001 -->
```

#### PageBuilder Content (S51)
Embed reusable content:
```html
[[S51:page_name]]          <!-- Include reusable page -->
[[S51:page_name:False]]    <!-- Include without wrapper -->
```

#### TeamRaiser Information
```html
[[S42]]  <!-- TeamRaiser campaign info -->
[[S48]]  <!-- TeamRaiser participant info -->
```

### Conditional Logic
Create dynamic content based on conditions:

**Basic Conditional Syntax**
```html
[[?condition::match_value::then_content::else_content]]
```

**Examples**
```html
<!-- Personalized greeting -->
[[?[[S1:first_name]]::John::Welcome back, John!::Hello, valued supporter!]]

<!-- Group-based content -->
[[?[[S45:1001]]::TRUE::Member content here::Public content here]]

<!-- State-specific content -->
[[?[[S1:home_stateprov]]::TX::Howdy, [[S1:first_name]]!::Hello, [[S1:first_name]]!]]
```

## Template Language

### CMS Template Variables
For advanced CMS development, use these syntaxes:

**Recommended Syntax**
```html
<t:value id="property_name" />
```

**Attribute Syntax**
```html
<img src="${url}" alt="${title}" />
```

**Legacy Syntax (Not Recommended)**
```html
<span class="templateVariable">property_name</span>
```

### Template Data Integration
```html
<!-- API data integration -->
<t:data name="openApi" class="convioApi" apiName="SRConsAPI" method="getUser" includeConsId="true"/>
<t:value id="openApi.getConsResponse.name.first" />

<!-- List processing -->
<t:list id="openApi.getConsGroupsResponse.group">
    <t:value id="id"/> - ${label}
</t:list>
```

## Content Management

### Reusable Content Strategy
Create modular, maintainable content:

1. **Global Blocks**: Reusable across multiple pages
2. **Component Libraries**: Standardized UI elements
3. **Template Inheritance**: Consistent page structure
4. **Wrapper Management**: Site-wide layout control

### Content Organization
```
Site Structure
├── Page Wrappers
│   ├── Header components
│   ├── Navigation elements
│   ├── Footer components
│   └── Sidebar elements
├── Reusable Pages
│   ├── Content blocks
│   ├── Forms
│   └── Dynamic elements
└── Component Library
    ├── Buttons
    ├── Cards
    └── Media elements
```

### Best Practices for Reusable Content
- Mark content as "reusable" in PageBuilder
- Use descriptive naming conventions
- Organize by function and frequency of use
- Document dependencies and requirements

## API Integration

### Available APIs
Luminate Online provides server-side APIs (prefixed with "SR"):
- **SRConsAPI**: Constituent data management
- **SRDonationAPI**: Donation processing
- **SRTeamRaiserAPI**: TeamRaiser functionality
- **SRSurveyAPI**: Survey data

### API Usage in CMS
```html
<!-- Basic API call -->
<t:data name="userData" 
        class="convioApi" 
        apiName="SRConsAPI" 
        method="getUser" 
        includeConsId="true"/>

<!-- With additional parameters -->
<t:data name="groupData" 
        group_id="1000" 
        class="convioApi" 
        apiName="SRConsAPI" 
        method="getGroupMembers"/>
```

### API Response Handling
```html
<!-- Display user data -->
User ID: <t:value id="userData.getConsResponse.cons_id" />
Name: <t:value id="userData.getConsResponse.name.first" /> 
      <t:value id="userData.getConsResponse.name.last" />
Email: <t:value id="userData.getConsResponse.email.primary_address" />
```

## HTML, CSS, and JavaScript Guidelines

### HTML Best Practices
- Use semantic HTML5 elements
- Ensure accessibility compliance
- Include proper meta tags for mobile responsiveness
- Use structured data where appropriate

### CSS Guidelines
- Implement mobile-first responsive design
- Use CSS Grid and Flexbox for layouts
- Follow BEM or similar naming conventions
- Optimize for performance (minimize file sizes)

### CSS Class Naming
Following Luminate conventions:
```css
/* Component-based naming */
.component-name__element--modifier

/* Utility classes */
.u-text-center
.u-margin-large
.u-hidden-mobile

/* State classes */
.is-active
.is-hidden
.is-loading
```

### JavaScript Integration
- Use modern ES6+ syntax when possible
- Implement progressive enhancement
- Handle API responses appropriately
- Ensure compatibility with Luminate's jQuery usage

### Form Integration
```html
<!-- Donation form integration -->
<form class="donation-form">
    <!-- Standard form fields -->
    <input type="text" name="first_name" required>
    
    <!-- Luminate-specific elements -->
    [[C1:donation_form_component]]
    
    <!-- Dynamic content -->
    [[?[[S45:donor_group]]::TRUE::
        <div class="donor-benefits">...</div>
    ::]]
</form>
```

## Best Practices

### Development Workflow
1. **Planning Phase**
   - Define content structure
   - Identify reusable components
   - Plan for personalization needs

2. **Development Phase**
   - Use version control for code snippets
   - Test across different user types
   - Validate dynamic content rendering

3. **Testing Phase**
   - Test logged-in vs. anonymous users
   - Verify S-tag functionality
   - Check mobile responsiveness
   - Test form submissions

4. **Deployment Phase**
   - Use staging environment when available
   - Deploy during low-traffic periods
   - Monitor for errors post-deployment

### Performance Optimization
- Minimize HTTP requests
- Optimize images and media
- Use efficient S-tag implementations
- Cache static resources appropriately

### Security Considerations
- Validate all user inputs
- Use HTTPS for sensitive operations
- Follow Luminate's security guidelines
- Implement proper error handling

### Accessibility Standards
- Follow WCAG 2.1 guidelines
- Use proper heading hierarchy
- Include alt text for images
- Ensure keyboard navigation support

## Common Workflows

### Creating a Personalized Landing Page
1. Create new PageBuilder page
2. Add dynamic greeting with S1 tags
3. Implement conditional content based on user groups
4. Add personalized call-to-action elements
5. Test with different user types

### Building a Donation Form
1. Use donation form components
2. Add dynamic gift arrays
3. Implement progress meters if needed
4. Customize thank-you messaging
5. Set up receipt configuration

### Email Template Development
1. Create responsive email templates
2. Use S-tags for personalization
3. Implement conditional content blocks
4. Test across email clients
5. Set up automated triggers

## Troubleshooting

### Common Issues
- **S-tags not rendering**: Check syntax and user permissions
- **Conditional logic errors**: Verify logical operators and structure
- **API calls failing**: Confirm API method and parameters
- **Mobile display issues**: Check responsive CSS implementation

### Debugging Techniques
- Use browser developer tools
- Check Luminate's preview mode
- Test with different user accounts
- Review server logs when available

## Resources and Documentation

### Official Documentation
- [Luminate Online Help Center](https://webfiles-sc1.blackbaud.com/files/support/helpfiles/luminate-online/help/luminateonline.html)
- [API Documentation](https://webfiles-sc1.blackbaud.com/files/support/helpfiles/lo/content/welcome.html)
- [Release Notes](https://webfiles-sc1.blackbaud.com/files/support/helpfiles/luminate-releasenotes/Luminate_Online/current.htm)

### Community Resources
- [Luminate Online Community](https://community.blackbaud.com/)
- [Blackbaud Knowledgebase](https://www.blackbaud.com/kb/index?page=home&LUM=T)
- [Training Resources](https://hello.blackbaud.com/Luminate-NewUser.html)

### Development Tools
- Content Editor (WYSIWYG)
- Preview functionality
- Template testing tools
- Browser developer tools

### Support Channels
- Blackbaud Customer Support
- Community forums
- Training webinars
- Documentation feedback

## Version Information

This reference guide is based on Luminate Online Version 25 (2025) and includes the latest features and best practices. Always refer to the current release notes for the most up-to-date information.

---

*This document serves as a comprehensive reference for web development in Luminate Online. It should be used in conjunction with official Blackbaud documentation and updated regularly as new features are released.*