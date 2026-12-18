workspace "Restaurant table reservations" "Table reservations of one restaurant: reserve, decide, seat." {

    model {
        guest = person "Guest" "Looks for a free table and reserves it"
        host = person "Host" "Decides on reservation requests and seats the guests who arrive"

        restaurantTableReservations = softwareSystem "Restaurant table reservations" "Tables, reservations and their decisions in one restaurant" {
            webApp = container "Web App" "Pages for guests and for the host" "HTML, JavaScript" "Browser"
            api = container "API" "Business rules and the REST API" "Python"
            database = container "Database" "Guests, tables, reservations, text messages to send" "SQLite" "Database"
        }

        smsService = softwareSystem "SMS Service" "Delivers the text messages to the guests" "External"

        guest -> webApp "Checks free tables, reserves and cancels with"
        host -> webApp "Decides on requests and seats guests with"
        webApp -> api "Calls" "JSON/HTTP"
        api -> database "Reads and writes" "SQL"
        api -> smsService "Sends text messages through" "HTTPS"
    }

    views {
        systemContext restaurantTableReservations "context" {
            include *
            autolayout tb
        }
        container restaurantTableReservations "containers" {
            include *
            autolayout tb
        }
        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #8a8a8a
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Database" {
                shape Cylinder
            }
            element "Browser" {
                shape WebBrowser
            }
        }
    }
}
