@ui @login
Feature: User login
  As a SauceDemo customer
  I want to log in to the store
  So that I can browse and buy products

  Background:
    Given I am on the login page

  @smoke
  Scenario: Successful login with valid credentials
    When I log in with username "standard_user" and password "secret_sauce"
    Then I should be redirected to the products page
    And the page title should be "Products"

  @regression @negative
  Scenario Outline: Login is rejected - <case>
    When I log in with username "<username>" and password "<password>"
    Then I should see the login error "<error>"

    Examples: Invalid credentials
      | case              | username        | password     | error                                                                     |
      | locked out user   | locked_out_user | secret_sauce | Epic sadface: Sorry, this user has been locked out.                       |
      | unknown user      | unknown_user    | secret_sauce | Epic sadface: Username and password do not match any user in this service |
      | wrong password    | standard_user   | not_a_secret | Epic sadface: Username and password do not match any user in this service |

    Examples: Missing fields
      | case              | username        | password     | error                              |
      | empty username    |                 | secret_sauce | Epic sadface: Username is required |
      | empty password    | standard_user   |              | Epic sadface: Password is required |
      | both fields empty |                 |              | Epic sadface: Username is required |

  @regression
  Scenario: User can log out
    Given I am logged in as "standard_user"
    When I log out
    Then I should be on the login page
